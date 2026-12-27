using System;
using System.IO;
using System.Text.Json;

namespace SmashRLGui
{
    /// <summary>
    /// Réglages de FSmashRL, enregistrés dans %APPDATA%\FSmashRL\settings.json.
    /// </summary>
    public class AppSettings
    {
        public string DossierSmashRL { get; set; } = "";
        public string Python { get; set; } = "py";
        public string PythonArgs { get; set; } = "-3.13";
        public bool ConsolesVisibles { get; set; } = true;
        public bool ConsolesDansFenetreSeparee { get; set; } = false;
        public bool ConsoleWindowsExterne { get; set; } = false;

        private static string Chemin
        {
            get
            {
                return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
                                    "FSmashRL", "settings.json");
            }
        }

        public static AppSettings Charger()
        {
            AppSettings s = null;
            try
            {
                if (File.Exists(Chemin))
                    s = JsonSerializer.Deserialize<AppSettings>(File.ReadAllText(Chemin));
            }
            catch (Exception)
            {
                s = null; // fichier abîmé : on repart des valeurs par défaut
            }
            if (s == null)
                s = new AppSettings();
            if (string.IsNullOrWhiteSpace(s.DossierSmashRL) || !Directory.Exists(s.DossierSmashRL))
                s.DossierSmashRL = DetecterDossierSmashRL();
            return s;
        }

        public void Sauver()
        {
            Directory.CreateDirectory(Path.GetDirectoryName(Chemin));
            File.WriteAllText(Chemin, JsonSerializer.Serialize(this, new JsonSerializerOptions { WriteIndented = true }));
        }

        /// <summary>
        /// FSmashRL vit dans SmashRL\FSmashRL : on remonte depuis l'exe
        /// (bin\Debug\net9.0-windows) jusqu'au dossier qui contient main.py.
        /// </summary>
        public static string DetecterDossierSmashRL()
        {
            DirectoryInfo d = new DirectoryInfo(AppContext.BaseDirectory);
            for (int i = 0; i < 8 && d != null; i++, d = d.Parent)
            {
                if (File.Exists(Path.Combine(d.FullName, "main.py")) && Directory.Exists(Path.Combine(d.FullName, "env")))
                    return d.FullName;
            }
            return "";   // à renseigner dans Fichier > Paramètres
        }
    }
}
