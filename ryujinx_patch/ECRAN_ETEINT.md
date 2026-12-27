# Ryujinx : survivre à l'écran éteint

Fichier `src/Ryujinx.Graphics.Vulkan/Window.cs` (base SHA256 36AAE406…C4FB7).

1. Ajouter `using System.Runtime.InteropServices;` après `using System.Linq;`.

2. Après `private bool _colorSpacePassthroughEnabled;` :

```csharp

        // SmashRL (2026-12-22) : éteindre l'écran rend la swapchain périmée, et
        // vkCreateSwapchainKHR a planté 7 fois dans vulkan-1.dll (non rattrapable
        // en .NET). La recréation attend donc une action clavier/souris : la nuit,
        // l'image reste figée mais le jeu continue de tourner.
        private bool _swapchainLost;
        private uint _swapchainLostTick;

        [StructLayout(LayoutKind.Sequential)]
        private struct LastInputInfo
        {
            public uint Size;
            public uint Time;
        }

        [DllImport("user32.dll")]
        [return: MarshalAs(UnmanagedType.Bool)]
        private static extern bool GetLastInputInfo(ref LastInputInfo info);
```

3. Juste avant `private void RecreateSwapchain()` :

```csharp
        private bool CanRecreateSwapchain()
        {
            if (!OperatingSystem.IsWindows())
            {
                return true;
            }

            if (!_swapchainLost)
            {
                _swapchainLost = true;
                _swapchainLostTick = (uint)Environment.TickCount;
            }

            LastInputInfo info = new() { Size = (uint)Marshal.SizeOf<LastInputInfo>() };

            // Différence signée : TickCount repasse par zéro tous les 49,7 jours.
            return !GetLastInputInfo(ref info) || unchecked((int)(info.Time - _swapchainLostTick)) > 0;
        }

```

4. Dans `RecreateSwapchain()`, après `_swapchainIsDirty = false;` : `_swapchainLost = false;`

5. Dans `Present`, remplacer le début (jusqu'à la fin de la boucle `while (true)`) par :

```csharp
            _gd.PipelineInternal.AutoFlush.Present();

            if (_swapchainIsDirty || _swapchainLost)
            {
                if (!CanRecreateSwapchain())
                {
                    _gd.FlushAllCommands();
                    return;
                }

                RecreateSwapchain();
            }

            uint nextImage = 0;
            int semaphoreIndex = _frameIndex++ % _imageAvailableSemaphores.Length;

            while (true)
            {
                Result acquireResult = _gd.SwapchainApi.AcquireNextImage(
                    _device,
                    _swapchain,
                    ulong.MaxValue,
                    _imageAvailableSemaphores[semaphoreIndex],
                    new Fence(),
                    ref nextImage);

                if (acquireResult == Result.ErrorOutOfDateKhr ||
                    acquireResult == Result.SuboptimalKhr ||
                    _swapchainIsDirty)
                {
                    if (!CanRecreateSwapchain())
                    {
                        _gd.FlushAllCommands();
                        return;
                    }

                    RecreateSwapchain();
                    semaphoreIndex = (_frameIndex - 1) % _imageAvailableSemaphores.Length;
                }
                else
                {
                    acquireResult.ThrowOnError();
                    break;
                }
            }
```

Fichier `src/Ryujinx/Program.cs` : tout au début de `Main`, avant toute autre instruction :

```csharp
            // SmashRL (2026-12-22) : OBS, RivaTuner et FPS Monitor s'injectent dans
            // Vulkan même fermés. Présents dans tous les plantages de vulkan-1.dll
            // examinés : désactivés pour ce processus uniquement.
            Environment.SetEnvironmentVariable("DISABLE_VULKAN_OBS_CAPTURE", "1");
            Environment.SetEnvironmentVariable("DISABLE_RTSS_LAYER", "1");
            Environment.SetEnvironmentVariable("DISABLE_LAYER", "1");
```
