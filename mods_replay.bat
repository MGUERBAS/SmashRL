@echo off
setlocal
REM ===================================================================
REM  SmashRL - Config de mods MINIMALE pour relire des replays (2026-12-21)
REM ===================================================================
REM  Sans aucun mod, les replays se lisent ; avec tous les mods, certains
REM  se desynchronisent ("Impossible de lire la video"). Pour convertir
REM  un replay, on n'a besoin QUE de Skyline + smashline + smash_rl_bridge.
REM
REM  Ce script DEPLACE (ne supprime rien) tous les autres plugins Skyline
REM  dans un dossier "plugins_off" a cote. Ryujinx doit etre FERME.
REM  Pour tout remettre : mods_normal.bat
REM
REM  Pour tester un plugin precis (recherche du coupable), ajoute son nom
REM  en argument pour le GARDER actif, ex :
REM      mods_replay.bat libarcropolis.nro libparam_config.nro
REM ===================================================================

tasklist /FI "IMAGENAME eq Ryujinx.exe" | find /I "Ryujinx.exe" >nul
if not errorlevel 1 (
    echo Ryujinx est ouvert : ferme-le d'abord.
    exit /b 1
)

set "KEEP= libsmashline_plugin.nro libsmash_rl_bridge.nro %* "

for %%D in (
    "%APPDATA%\Ryujinx\sdcard\atmosphere\contents\01006A800016E000\romfs\skyline\plugins"
    "%APPDATA%\Ryujinx\mods\contents\01006a800016e000\Arc\romfs\skyline\plugins"
) do (
    if exist "%%~D" (
        if not exist "%%~D\..\plugins_off" mkdir "%%~D\..\plugins_off"
        for %%F in ("%%~D\*.nro") do (
            echo %KEEP% | find /I " %%~nxF " >nul
            if errorlevel 1 (
                move /Y "%%~F" "%%~D\..\plugins_off\" >nul
                echo   desactive : %%~nxF  [%%~D]
            ) else (
                echo   garde     : %%~nxF  [%%~D]
            )
        )
    )
)
echo.
echo Config replay prete. Lance Ryujinx, relis le replay, puis record_replay.py.
echo Pour revenir a la normale : mods_normal.bat
