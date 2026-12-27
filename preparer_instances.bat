@echo off
REM SmashRL - un dossier de donnees Ryujinx par instance (v2, 2026-12-19)
REM
REM Deux Ryujinx ne peuvent pas partager %APPDATA%\Ryujinx : le second
REM trouve les sauvegardes verrouillees (ResultFsTargetLocked) et plante.
REM Mais copier tout le dossier coute 6-7 Go par instance. Donc :
REM   LIES (junction, 0 octet, lecture seule pour Ryujinx) :
REM     mods\                 -> mods Skyline, dont smash_rl_bridge.nro
REM                              (un .nro recompile sert a TOUTES les instances)
REM     bis\system\Contents\  -> firmware
REM   PAS COPIE (chaque instance refait le sien, il grossit avec le temps) :
REM     games\<jeu>\cache\    -> caches PPTC + shaders, ecrits en continu
REM                              (saccades les premieres parties de l'instance)
REM     Logs\
REM   (le reste de games\ EST copie : updates.json / dlc.json disent quelle
REM    mise a jour charger. Sans eux, Smash demarre en v0 et ARCropolis
REM    affiche "Error 69 - Smash Ultimate requires an update".)
REM   COPIES (petits, ou ecrits par Ryujinx -> doivent etre separes) :
REM     tout le reste : sauvegardes (bis\user, bis\system\save), cles
REM     (system\), profils, sdcard\, Config.json (manette Joueur 1)
REM
REM Usage : preparer_instances.bat 2      (prepare Ryujinx_SmashRL_1)
REM FERME TOUS LES RYUJINX AVANT. Relancable sans risque : refait les liens
REM et garde le cache deja construit par l'instance.
setlocal
set SRC=%APPDATA%\Ryujinx
set N=%1
if "%N%"=="" set N=2
set /a LAST=%N%-1
if %LAST% LSS 1 (
    echo Rien a faire : l'instance 0 utilise deja %SRC%.
    goto :eof
)
for /L %%i in (1,1,%LAST%) do call :prepare %%i
echo.
echo Termine.
endlocal
goto :eof

:prepare
set DST=%APPDATA%\Ryujinx_SmashRL_%1
echo.
echo === Instance %1 : %DST%
REM Copie de tout sauf les dossiers lies / non copies.
robocopy "%SRC%" "%DST%" /E /XJ /XD "%SRC%\Logs" "%SRC%\games" "%SRC%\mods" "%SRC%\bis\system\Contents" /NFL /NDL /NJH /NP
call :link "%DST%\mods" "%SRC%\mods"
call :link "%DST%\bis\system\Contents" "%SRC%\bis\system\Contents"
REM games\ sans les caches (choix de mise a jour / DLC inclus).
robocopy "%SRC%\games" "%DST%\games" /E /XD cache /NFL /NDL /NJH /NP
goto :eof

:link
REM %1 = lien a creer, %2 = cible. "rmdir" sans /S retire un lien existant
REM sans toucher a sa cible ; s'il echoue, c'est une vraie copie (v1) :
REM on la supprime (la cible originale, elle, n'est jamais touchee).
if exist "%~1\" (
    rmdir "%~1" 2>nul
    if exist "%~1\" rmdir /S /Q "%~1"
)
mklink /J "%~1" "%~2" >nul && echo   lien : %~1
goto :eof
