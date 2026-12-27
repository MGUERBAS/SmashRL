@echo off
REM ===================================================================
REM  SmashRL - Remet tous les plugins Skyline deplaces par mods_replay.bat
REM  (dossier "plugins_off" -> "plugins"). Ryujinx doit etre FERME.
REM ===================================================================

tasklist /FI "IMAGENAME eq Ryujinx.exe" | find /I "Ryujinx.exe" >nul
if not errorlevel 1 (
    echo Ryujinx est ouvert : ferme-le d'abord.
    exit /b 1
)

for %%D in (
    "%APPDATA%\Ryujinx\sdcard\atmosphere\contents\01006A800016E000\romfs\skyline"
    "%APPDATA%\Ryujinx\mods\contents\01006a800016e000\Arc\romfs\skyline"
) do (
    if exist "%%~D\plugins_off" (
        for %%F in ("%%~D\plugins_off\*.nro") do (
            move /Y "%%~F" "%%~D\plugins\" >nul
            echo   reactive : %%~nxF  [%%~D]
        )
    )
)
echo.
echo Tous les plugins sont de retour.
