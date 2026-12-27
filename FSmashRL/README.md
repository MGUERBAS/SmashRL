# FSmashRL : interface WinForms de SmashRL

Un bouton par script, une fenêtre d'options par commande, une console intégrée par script lancé.

## Compiler et lancer

Prérequis : SDK .NET 9 (le même que pour Ryujinx).

```
cd FSmashRL
dotnet build -c Release
bin\Release\net9.0-windows\FSmashRL.exe
```

Ou ouvre `FSmashRL.csproj` dans Visual Studio (les forms s'ouvrent dans le concepteur).

L'exe retrouve tout seul le dossier SmashRL (il remonte jusqu'au dossier qui contient `main.py`).
Sinon : Fichier > Paramètres. Les réglages sont dans `%APPDATA%\FSmashRL\settings.json`.

## Fichiers

| Fichier | Rôle |
|---|---|
| `FSmashRL.cs` | Fenêtre principale : MenuStrip, boutons (un gestionnaire Click par commande), gestion des consoles |
| `Commandes\F*.cs` | Une form par commande (options = argparse réel du script). Expose `Script` et `Arguments` |
| `ConsoleView.cs` | Console intégrée (UserControl) : sortie en direct, saisie stdin, Arrêter / Effacer / Détacher / Fermer |
| `FConsole.cs` | Fenêtre fille d'une console détachée (la fermer la rattache) |
| `FConsoles.cs` | Fenêtre fille qui regroupe toutes les consoles (Affichage > Consoles dans une fenêtre séparée) |
| `ScriptProcess.cs` | Lance `py -3.13 -u script.py ...` ou `cmd /c script.bat ...`, capture stdout/stderr |
| `FParametres.cs`, `AppSettings.cs` | Dossier SmashRL, commande Python |

## À savoir

- La zone de saisie en bas d'une console envoie une ligne au script (menu de `main.py`, « Appuie sur Entrée » à la fin...).
- **Arrêter** pendant l'entraînement : sauvegarde un checkpoint puis arrête (voir `utils/arret.py`). Le bouton devient
  « Forcer l'arrêt » en attendant. Fermer la console ou FSmashRL sauvegarde aussi.
- Pour les autres scripts, **Arrêter** tue le script ET ses sous-process, sans sauvegarde :
  pour `record_human_play.py`, arrête avec F10 pour que la dernière partie soit sauvegardée.
- Les diagnostics sans option se lancent directement au clic.
- Scripts > « Lancer dans une console Windows externe » : repli si un script a besoin d'une vraie console.
- Ajouter une commande : une form `Commandes\FNouvelle.cs` (copier une existante), un bouton dans le concepteur de
  FSmashRL et son gestionnaire Click sur le modèle des autres.
