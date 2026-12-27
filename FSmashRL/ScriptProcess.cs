using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Threading.Tasks;

namespace SmashRLGui
{
    /// <summary>
    /// Un script lancé (python ou .bat) dont la sortie est capturée en direct.
    /// Les événements arrivent sur un thread d'arrière-plan : la ConsoleView
    /// repasse sur le thread de l'interface avant de toucher aux contrôles.
    /// </summary>
    public sealed class ScriptProcess : IDisposable
    {
        private readonly Process process;
        private bool demarre;

        // Arrêt propre (voir utils/arret.py) : le script crée fichierArret + ".pret"
        // quand il sait sauvegarder à l'arrêt, FSmashRL crée fichierArret pour le demander.
        private readonly string fichierArret =
            Path.Combine(Path.GetTempPath(), "FSmashRL_arret_" + Guid.NewGuid().ToString("N"));

        /// <summary>Un arrêt avec sauvegarde a été demandé, le script est en train de finir.</summary>
        public bool ArretDemande { get; private set; }

        /// <summary>Texte reçu (texte, true si stderr).</summary>
        public event Action<string, bool> TexteRecu;

        /// <summary>Le process est terminé et toute sa sortie a été lue (code de sortie).</summary>
        public event Action<int> Termine;

        public string LigneDeCommande { get; }

        public bool EnCours
        {
            get
            {
                try { return demarre && !process.HasExited; }
                catch (InvalidOperationException) { return false; }
            }
        }

        public ScriptProcess(string fichier, IEnumerable<string> arguments, string dossierTravail, Encoding encodageSortie)
        {
            ProcessStartInfo psi = new ProcessStartInfo(fichier)
            {
                WorkingDirectory = dossierTravail,
                UseShellExecute = false,
                CreateNoWindow = true,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                RedirectStandardInput = true,
                StandardOutputEncoding = encodageSortie,
                StandardErrorEncoding = encodageSortie,
                StandardInputEncoding = new UTF8Encoding(false), // pas de BOM dans input()
            };
            foreach (string a in arguments)
                psi.ArgumentList.Add(a);
            // Sortie Python non bufferisée et en UTF-8 (les emojis des logs).
            psi.Environment["PYTHONUNBUFFERED"] = "1";
            psi.Environment["PYTHONIOENCODING"] = "utf-8";
            psi.Environment["PYTHONUTF8"] = "1";
            psi.Environment["SMASHRL_STOP_FILE"] = fichierArret;

            process = new Process { StartInfo = psi };
            LigneDeCommande = Outils.Citer(fichier) + " " + Outils.Joindre(arguments);
        }

        public void Demarrer()
        {
            process.Start();
            demarre = true;
            Task lectureSortie = LireAsync(process.StandardOutput, false);
            Task lectureErreurs = LireAsync(process.StandardError, true);
            Task.Run(async () =>
            {
                await Task.WhenAll(lectureSortie, lectureErreurs).ConfigureAwait(false);
                await process.WaitForExitAsync().ConfigureAwait(false);
                SupprimerFichiersArret();
                Termine?.Invoke(process.ExitCode);
            });
        }

        // Lecture par blocs (et non par lignes) : les invites sans retour à la ligne
        // comme « Choix : » de main.py s'affichent tout de suite.
        private async Task LireAsync(StreamReader lecteur, bool erreur)
        {
            char[] tampon = new char[4096];
            try
            {
                int n;
                while ((n = await lecteur.ReadAsync(tampon, 0, tampon.Length).ConfigureAwait(false)) > 0)
                    TexteRecu?.Invoke(new string(tampon, 0, n), erreur);
            }
            catch (Exception) { /* process tué pendant la lecture */ }
        }

        /// <summary>Envoie une ligne sur l'entrée du script. Renvoie false si elle n'a pas pu partir.</summary>
        public bool EnvoyerLigne(string ligne)
        {
            if (!EnCours)
                return false;
            try
            {
                // "\n" seul : Python lit le stdin d'un pipe en texte, input() renvoie la ligne sans le retour.
                process.StandardInput.Write(ligne + "\n");
                process.StandardInput.Flush();
                return true;
            }
            catch (Exception)
            {
                return false; // le script a fermé son entrée
            }
        }

        /// <summary>
        /// Demande au script de sauvegarder puis de s'arrêter. Un script qui ne sait pas
        /// le faire (ou pas encore : chargement, menu de main.py) est tué tout de suite.
        /// Renvoie true si le script est en train de sauvegarder.
        /// </summary>
        public bool DemanderArret()
        {
            if (!EnCours)
                return false;
            if (ArretDemande)
                return true;
            if (!File.Exists(fichierArret + ".pret"))
            {
                Arreter();
                return false;
            }
            File.WriteAllText(fichierArret, "");
            ArretDemande = true;
            return true;
        }

        private void SupprimerFichiersArret()
        {
            try
            {
                File.Delete(fichierArret);
                File.Delete(fichierArret + ".pret");
            }
            catch (Exception) { /* fichiers vides dans %TEMP% : sans conséquence */ }
        }

        /// <summary>Tue le script et tous ses sous-process (Ryujinx lancé par l'entraînement compris), sans sauvegarde.</summary>
        public void Arreter()
        {
            try
            {
                if (EnCours)
                    process.Kill(true);
            }
            catch (Exception) { }
        }

        public void Dispose()
        {
            Arreter();
            process.Dispose();
        }
    }
}
