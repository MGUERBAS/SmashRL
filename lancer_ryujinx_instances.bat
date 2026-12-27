@echo off
REM SmashRL - lance N Ryujinx, chacun avec SA manette virtuelle (2026-12-19)
REM Usage : lancer_ryujinx_instances.bat 3     (instances 0, 1 et 2)
REM Instance 0 = memoire "SmashRL_GamepadState" (comme avant),
REM instance N = "SmashRL_GamepadState_N". Doit correspondre a
REM emulator.instances dans config\default.yaml.
REM Inutile si tu laisses l'entrainement lancer Ryujinx lui-meme.
REM Lance d'abord preparer_instances.bat (un dossier de donnees par instance).
setlocal
set RYUJINX=C:\CHEMIN\VERS\ryujinx-1.3.3\src\Ryujinx\bin\Release\net9.0\Ryujinx.exe
set ROM=C:\CHEMIN\VERS\TON_JEU.nsp
set N=%1
if "%N%"=="" set N=2
set /a LAST=%N%-1
for /L %%i in (0,1,%LAST%) do (
    echo Lancement de l'instance %%i...
    set SMASHRL_INSTANCE=%%i
    if %%i==0 (
        start "Ryujinx %%i" "%RYUJINX%" "%ROM%"
    ) else (
        start "Ryujinx %%i" "%RYUJINX%" --root-data-dir "%APPDATA%\Ryujinx_SmashRL_%%i" "%ROM%"
    )
    timeout /t 5 /nobreak >nul
)
endlocal
