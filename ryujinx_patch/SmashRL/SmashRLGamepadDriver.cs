using System;
using System.Collections.Generic;

namespace Ryujinx.Input.SmashRL
{
    /// <summary>
    /// Driver exposant DEUX manettes virtuelles : id="smashrl_p1" (IA) et,
    /// depuis le self-play (2026-12-20), id="smashrl_p2" (adversaire IA),
    /// pilotée par le process Python SmashRL via mémoire partagée (voir
    /// SmashRLGamepad). Sélectionnable dans Configuration des contrôleurs
    /// → Joueur 1, comme n'importe quelle manette physique.
    ///
    /// Ne remplace PAS SDL2GamepadDriver — voir CompositeGamepadDriver, qui
    /// combine les deux pour garder les manettes physiques utilisables en
    /// parallèle (Steam Input, navigation manette Windows, etc. restent
    /// indépendants et non affectés).
    ///
    /// La manette est toujours présente dès la construction (contrairement
    /// à SDL2 où les manettes physiques peuvent être branchées/débranchées
    /// en cours de route) — GamepadsIds la liste en permanence, pas besoin
    /// de logique de hotplug ni de lever OnGamepadConnected.
    /// </summary>
    public class SmashRLGamepadDriver : IGamepadDriver
    {
        public const string GamepadId = SmashRLGamepad.P1Id;
        // SELF-PLAY (2026-12-20) : 2e manette (P2), mémoire partagée
        // séparée — voir SmashRLGamepad.SharedMemoryNameFor().
        public const string GamepadIdP2 = SmashRLGamepad.P2Id;

        public string DriverName => "SmashRL";

        public ReadOnlySpan<string> GamepadsIds => new[] { GamepadId, GamepadIdP2 };

        // Jamais levés : la manette virtuelle ne se (dé)connecte jamais
        // après construction. Présents uniquement pour satisfaire
        // l'interface IGamepadDriver.
        public event Action<string> OnGamepadConnected;
        public event Action<string> OnGamepadDisconnected;

        // BUG CORRIGÉ (crash ObjectDisposedException empirique) : ce driver
        // renvoyait AVANT une unique instance SmashRLGamepad partagée entre
        // TOUS les appelants de GetGamepad(). Or Ryujinx a plusieurs
        // consommateurs indépendants qui appellent GetGamepad() séparément
        // et disposent CHACUN leur propre référence quand ils ont fini —
        // ex: le visualiseur de stick dans la fenêtre "Configuration des
        // contrôleurs" (StickVisualizer) ET le vrai NpadController utilisé
        // pendant le jeu. Avec une instance partagée, fermer/rafraîchir la
        // fenêtre de config disposait l'accessor mémoire pour TOUT LE
        // MONDE, y compris NpadController encore en train de jouer —
        // d'où le crash "Cannot access a closed accessor" dès qu'on
        // changeait de manette dans le menu en plein match.
        //
        // Fix : chaque appel construit une NOUVELLE instance, avec son
        // propre handle indépendant sur le même MemoryMappedFile nommé
        // (Windows autorise plusieurs handles concurrents sur un même
        // mapping partagé — CreateOrOpen() est sûr à appeler plusieurs
        // fois). Disposer une instance ne touche plus aux autres.
        public IGamepad GetGamepad(string id)
        {
            return id == GamepadId || id == GamepadIdP2 ? new SmashRLGamepad(id) : null;
        }

        public IEnumerable<IGamepad> GetGamepads()
        {
            yield return new SmashRLGamepad(GamepadId);
            yield return new SmashRLGamepad(GamepadIdP2);
        }

        public void Clear() { }

        public void Dispose() { }
    }
}
