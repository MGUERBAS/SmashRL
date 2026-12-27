# Patch Ryujinx 1.3.3

Il ajoute deux manettes virtuelles (« SmashRL Virtual Gamepad » et
« SmashRL Virtual Gamepad P2 ») que Python pilote par mémoire partagée.

1. Récupère le code source de Ryujinx (projet Ryubing), version **1.3.3**.
2. Copie le dossier `SmashRL/` d'ici dans `src/Ryujinx.Input/`.
3. Dans `src/Ryujinx/UI/Windows/MainWindow.axaml.cs`, ajoute en haut
   `using Ryujinx.Input.SmashRL;`, puis remplace (vers la ligne 108) :

   ```csharp
   InputManager = new InputManager(new AvaloniaKeyboardDriver(this), new SDL2GamepadDriver());
   ```

   par :

   ```csharp
   InputManager = new InputManager(new AvaloniaKeyboardDriver(this),
       new CompositeGamepadDriver(new SDL2GamepadDriver(), new SmashRLGamepadDriver()));
   ```

4. Facultatif : `ECRAN_ETEINT.md` évite un plantage quand l'écran s'éteint
   pendant un long entraînement.
5. Avec le SDK .NET 9, à la racine de Ryujinx : `dotnet build -c Release`.
   L'exécutable est `src/Ryujinx/bin/Release/net9.0/Ryujinx.exe`.

La version 1.4.0 de Ryubing a changé la gestion des manettes : ce patch vise la
1.3.3 uniquement.
