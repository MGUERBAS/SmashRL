using System;
using System.Collections.Generic;
using System.Linq;

namespace Ryujinx.Input.SmashRL
{
    /// <summary>
    /// Combine plusieurs IGamepadDriver en un seul, pour que Ryujinx voie à
    /// la fois les manettes physiques (SDL2GamepadDriver) ET la manette
    /// virtuelle SmashRL (SmashRLGamepadDriver) dans le même menu de
    /// configuration des contrôleurs.
    ///
    /// InputManager n'accepte qu'UN SEUL IGamepadDriver (confirmé en lisant
    /// src/Ryujinx.Input/HLE/InputManager.cs de la 1.3.3 — constructeur
    /// (IGamepadDriver keyboardDriver, IGamepadDriver gamepadDriver), pas
    /// une liste) — ce wrapper est donc nécessaire, pas juste une
    /// commodité.
    ///
    /// PATCH À APPLIQUER (deux emplacements confirmés par grep dans cette
    /// version) :
    ///
    ///   src/Ryujinx/UI/Windows/MainWindow.axaml.cs, ligne ~108 :
    ///     AVANT : InputManager = new InputManager(new AvaloniaKeyboardDriver(this), new SDL2GamepadDriver());
    ///     APRÈS : InputManager = new InputManager(new AvaloniaKeyboardDriver(this),
    ///                 new CompositeGamepadDriver(new SDL2GamepadDriver(), new SmashRLGamepadDriver()));
    ///
    ///   src/Ryujinx/Headless/HeadlessRyujinx.cs, ligne ~183 (si jamais un
    ///   lancement headless est utilisé un jour pour l'entraînement) :
    ///     AVANT : _inputManager = new InputManager(new SDL2KeyboardDriver(), new SDL2GamepadDriver());
    ///     APRÈS : _inputManager = new InputManager(new SDL2KeyboardDriver(),
    ///                 new CompositeGamepadDriver(new SDL2GamepadDriver(), new SmashRLGamepadDriver()));
    ///
    ///   N'oublie pas le using Ryujinx.Input.SmashRL; en haut de ces deux fichiers.
    /// </summary>
    public class CompositeGamepadDriver : IGamepadDriver
    {
        private readonly IGamepadDriver[] _drivers;

        public string DriverName => "Composite";

        public ReadOnlySpan<string> GamepadsIds
        {
            get
            {
                var ids = new List<string>();
                foreach (IGamepadDriver driver in _drivers)
                {
                    ids.AddRange(driver.GamepadsIds.ToArray());
                }
                return ids.ToArray();
            }
        }

        public event Action<string> OnGamepadConnected;
        public event Action<string> OnGamepadDisconnected;

        public CompositeGamepadDriver(params IGamepadDriver[] drivers)
        {
            _drivers = drivers;

            foreach (IGamepadDriver driver in _drivers)
            {
                driver.OnGamepadConnected += id => OnGamepadConnected?.Invoke(id);
                driver.OnGamepadDisconnected += id => OnGamepadDisconnected?.Invoke(id);
            }
        }

        public IGamepad GetGamepad(string id)
        {
            foreach (IGamepadDriver driver in _drivers)
            {
                IGamepad gamepad = driver.GetGamepad(id);
                if (gamepad != null)
                {
                    return gamepad;
                }
            }

            return null;
        }

        public IEnumerable<IGamepad> GetGamepads()
        {
            return _drivers.SelectMany(d => d.GetGamepads());
        }

        public void Clear()
        {
            foreach (IGamepadDriver driver in _drivers)
            {
                driver.Clear();
            }
        }

        public void Dispose()
        {
            foreach (IGamepadDriver driver in _drivers)
            {
                driver.Dispose();
            }
        }
    }
}
