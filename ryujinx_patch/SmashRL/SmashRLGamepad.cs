using Ryujinx.Common.Configuration.Hid;
using System;
using System.IO.MemoryMappedFiles;
using System.Numerics;
using System.Runtime.InteropServices;

namespace Ryujinx.Input.SmashRL
{
    /// <summary>
    /// Miroir EXACT de la structure ctypes côté Python (input_sender.py).
    /// Pack = 1 des deux côtés — sans ça, le compilateur C# et ctypes
    /// peuvent insérer un padding différent et désynchroniser les champs
    /// (même classe de bug que le versioning strict déjà appliqué au mod
    /// Skyline du projet — RÈGLE : si tu ajoutes/retires/réordonnes un
    /// champ ici, fais EXACTEMENT le même changement côté Python ET
    /// incrémente ExpectedVersion des deux côtés).
    /// </summary>
    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    internal struct SmashRLPadState
    {
        public uint Magic;
        public uint Version;
        public uint FrameCounter;   // Incrémenté par Python à chaque écriture — pas encore
                                     // utilisé pour une détection de staleness côté C#, mais
                                     // réservé pour ça si besoin plus tard (mêmes principes
                                     // que _is_live() dans mod_bridge.py).
        public uint Buttons;
        public float StickX;
        public float StickY;
        public uint AckCounter;     // v2 (2026-12-21, lockstep) : ÉCRIT PAR RYUJINX —
                                     // FrameCounter vu lors de la dernière prise d'état
                                     // de la manette. Python attend AckCounter ==
                                     // FrameCounter avant de laisser le jeu avancer.
    }

    /// <summary>
    /// Manette virtuelle unique pilotée par mémoire partagée. Le process
    /// Python (SmashRL) écrit dans le même MemoryMappedFile via mmap avec
    /// tagname identique — sous Windows, MemoryMappedFile.CreateOrOpen()
    /// et mmap.mmap(-1, size, tagname=...) ciblent la même primitive de
    /// mémoire partagée nommée (CreateFileMappingW), donc aucun protocole
    /// réseau n'est nécessaire.
    /// </summary>
    public class SmashRLGamepad : IGamepad
    {
        public const uint Magic = 0x534D5250;   // arbitraire, sert juste à valider le mapping
        public const uint ExpectedVersion = 2;   // v2 = + AckCounter (28 octets)
        // MULTI-INSTANCES (2026-12-19) : le nom de la mémoire partagée
        // dépend de la variable d'environnement SMASHRL_INSTANCE, lue UNE
        // fois au démarrage de Ryujinx. Absente, vide, invalide ou "0" ->
        // "SmashRL_GamepadState" (nom historique, rien ne change pour un
        // Ryujinx lancé à la main comme avant). N >= 1 ->
        // "SmashRL_GamepadState_N". Chaque Ryujinx a donc SA manette
        // virtuelle, et Python (input_sender.shared_memory_name()) calcule
        // exactement le même nom. RÈGLE : garder les deux en phase.
        public const string BaseSharedMemoryName = "SmashRL_GamepadState";
        public const string InstanceEnvVar = "SMASHRL_INSTANCE";
        public static readonly int InstanceId = ReadInstanceId();
        public static readonly string SharedMemoryName =
            InstanceId == 0 ? BaseSharedMemoryName : $"{BaseSharedMemoryName}_{InstanceId}";

        // SELF-PLAY (2026-12-20) : 2e manette virtuelle pour P2, pilotée
        // par l'adversaire IA. Id "smashrl_p2", mémoire = nom P1 + "_P2"
        // ("SmashRL_GamepadState_P2", "SmashRL_GamepadState_1_P2", ...).
        // La manette P1 garde EXACTEMENT son Id, son nom et sa mémoire :
        // la config "Joueur 1 = SmashRL Virtual Gamepad" reste valide.
        // Python : input_sender.shared_memory_name(instance_id, player).
        public const string P1Id = "smashrl_p1";
        public const string P2Id = "smashrl_p2";
        public const string P2Suffix = "_P2";

        public static string SharedMemoryNameFor(string id) =>
            id == P2Id ? SharedMemoryName + P2Suffix : SharedMemoryName;

        private static int ReadInstanceId()
        {
            string raw = Environment.GetEnvironmentVariable(InstanceEnvVar);
            return int.TryParse(raw, out int id) && id > 0 ? id : 0;
        }
        public static readonly int SharedMemorySize = Marshal.SizeOf<SmashRLPadState>(); // 28 octets (pack=1)

        // Bits du champ Buttons — DOIVENT matcher exactement le mapping
        // choisi côté input_sender.py. Volontairement plus large que les 5
        // boutons utilisés par l'entraînement (ATTACK/SPECIAL/JUMP/SHIELD/
        // GRAB) pour couvrir aussi la navigation dans les menus Ryujinx
        // (Dpad/Plus/Minus), utile si gamepad_control.py est un jour migré
        // sur ce même canal plutôt que vgamepad.
        public const uint BitA           = 1u << 0;
        public const uint BitB           = 1u << 1;
        public const uint BitX           = 1u << 2;
        public const uint BitY           = 1u << 3;
        public const uint BitL           = 1u << 4;
        public const uint BitR           = 1u << 5;
        public const uint BitZL          = 1u << 6;
        public const uint BitZR          = 1u << 7;
        public const uint BitDpadUp      = 1u << 8;
        public const uint BitDpadDown    = 1u << 9;
        public const uint BitDpadLeft    = 1u << 10;
        public const uint BitDpadRight   = 1u << 11;
        public const uint BitPlus        = 1u << 12;
        public const uint BitMinus       = 1u << 13;
        public const uint BitLStickClick = 1u << 14;
        public const uint BitRStickClick = 1u << 15;

        private readonly MemoryMappedFile _mmf;
        private readonly MemoryMappedViewAccessor _accessor;

        public GamepadFeaturesFlag Features => GamepadFeaturesFlag.None;
        public string Id { get; }
        // Nom ET Id volontairement IDENTIQUES dans toutes les instances :
        // la config "Joueur 1 = SmashRL Virtual Gamepad" (partagée par tous
        // les Ryujinx) reste valide partout. Seule la mémoire lue change.
        // P2 a un nom distinct pour la reconnaître dans le menu Joueur 2.
        public string Name => Id == P2Id ? "SmashRL Virtual Gamepad P2" : "SmashRL Virtual Gamepad";
        public bool IsConnected => true;   // manette virtuelle : toujours "branchée"

        public SmashRLGamepad(string id)
        {
            Id = id;

            // CreateOrOpen : peu importe si Ryujinx démarre avant ou après
            // le process Python — celui qui arrive en premier crée le
            // mapping, l'autre le rejoint simplement.
            _mmf = MemoryMappedFile.CreateOrOpen(SharedMemoryNameFor(id), SharedMemorySize);
            _accessor = _mmf.CreateViewAccessor(0, SharedMemorySize);
        }

        /// <summary>
        /// Lit l'état courant. Retourne false (état par défaut, tout
        /// neutre/relâché) si le magic/version ne correspond pas — soit le
        /// process Python n'a encore rien écrit, soit une désynchro de
        /// version. Échec silencieux volontaire : mieux vaut aucun input
        /// que planter le rendu à 60fps.
        /// </summary>
        private bool TryReadState(out SmashRLPadState state)
        {
            _accessor.Read(0, out state);
            return state.Magic == Magic && state.Version == ExpectedVersion;
        }

        public bool IsPressed(GamepadButtonInputId inputId)
        {
            if (!TryReadState(out SmashRLPadState state))
            {
                return false;
            }

            return inputId switch
            {
                GamepadButtonInputId.A             => (state.Buttons & BitA) != 0,
                GamepadButtonInputId.B             => (state.Buttons & BitB) != 0,
                GamepadButtonInputId.X             => (state.Buttons & BitX) != 0,
                GamepadButtonInputId.Y             => (state.Buttons & BitY) != 0,
                GamepadButtonInputId.LeftShoulder  => (state.Buttons & BitL) != 0,
                GamepadButtonInputId.RightShoulder => (state.Buttons & BitR) != 0,
                GamepadButtonInputId.LeftTrigger   => (state.Buttons & BitZL) != 0,
                GamepadButtonInputId.RightTrigger  => (state.Buttons & BitZR) != 0,
                GamepadButtonInputId.DpadUp        => (state.Buttons & BitDpadUp) != 0,
                GamepadButtonInputId.DpadDown      => (state.Buttons & BitDpadDown) != 0,
                GamepadButtonInputId.DpadLeft      => (state.Buttons & BitDpadLeft) != 0,
                GamepadButtonInputId.DpadRight     => (state.Buttons & BitDpadRight) != 0,
                GamepadButtonInputId.Plus          => (state.Buttons & BitPlus) != 0,
                GamepadButtonInputId.Minus         => (state.Buttons & BitMinus) != 0,
                GamepadButtonInputId.LeftStick     => (state.Buttons & BitLStickClick) != 0,
                GamepadButtonInputId.RightStick    => (state.Buttons & BitRStickClick) != 0,
                _ => false,
            };
        }

        public (float, float) GetStick(StickInputId inputId)
        {
            // Seul le stick gauche est piloté (DI/mash de SmashRL). Le
            // stick droit (caméra, non utilisé en combat) reste neutre.
            if (inputId != StickInputId.Left)
            {
                return (0f, 0f);
            }

            if (!TryReadState(out SmashRLPadState state))
            {
                return (0f, 0f);
            }

            return (state.StickX, state.StickY);
        }

        public Vector3 GetMotionData(MotionInputId inputId) => Vector3.Zero;

        public void SetTriggerThreshold(float triggerThreshold) { }

        public void SetConfiguration(InputConfig configuration) { }

        public void SetLed(uint packedRgb) { }

        public void Rumble(float lowFrequency, float highFrequency, uint durationMs) { }

        public GamepadStateSnapshot GetMappedStateSnapshot() => SnapshotAndAck();

        public GamepadStateSnapshot GetStateSnapshot() => SnapshotAndAck();

        // Offset de AckCounter dans SmashRLPadState (pack=1).
        private static readonly int AckOffset =
            (int)Marshal.OffsetOf<SmashRLPadState>(nameof(SmashRLPadState.AckCounter));

        /// <summary>
        /// Prend l'état de la manette puis accuse réception du FrameCounter
        /// lu AVANT la prise (Python écrit FrameCounter en dernier : l'état
        /// pris est donc au moins aussi récent que ce compteur). Sert au
        /// lockstep (v18 du mod) : Python ne laisse le jeu avancer qu'une
        /// fois l'input réellement passé dans Ryujinx.
        /// </summary>
        private GamepadStateSnapshot SnapshotAndAck()
        {
            bool valid = TryReadState(out SmashRLPadState before);
            GamepadStateSnapshot snapshot = IGamepad.GetStateSnapshot(this);
            if (valid)
            {
                _accessor.Write(AckOffset, before.FrameCounter);
            }
            return snapshot;
        }

        public void Dispose()
        {
            _accessor?.Dispose();
            _mmf?.Dispose();
        }
    }
}
