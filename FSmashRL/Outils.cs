using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>Petites fonctions partagées par les forms.</summary>
    public static class Outils
    {
        /// <summary>Recolle une liste d'arguments en ligne de commande lisible (guillemets si espace).</summary>
        public static string Joindre(IEnumerable<string> args)
        {
            return string.Join(" ", args.Select(Citer));
        }

        public static string Citer(string a)
        {
            if (a.Length > 0 && a.IndexOfAny(new[] { ' ', '\t', '"', '&', '|', '<', '>', '^' }) < 0)
                return a;
            return "\"" + a.Replace("\"", "\\\"") + "\"";
        }

        /// <summary>Nombre au format attendu par Python (point décimal, pas de zéros inutiles).</summary>
        public static string Nombre(decimal v)
        {
            return ((double)v).ToString("G", CultureInfo.InvariantCulture);
        }

        /// <summary>Chemin relatif au dossier SmashRL s'il est dedans, sinon absolu.</summary>
        public static string CheminRelatif(string dossierBase, string chemin)
        {
            try
            {
                string rel = Path.GetRelativePath(dossierBase, chemin);
                if (!rel.StartsWith("..") && !Path.IsPathRooted(rel))
                    return rel.Replace('\\', '/');
            }
            catch (ArgumentException) { }
            return chemin;
        }

        public static string CheminAbsolu(string dossierBase, string chemin)
        {
            if (string.IsNullOrWhiteSpace(chemin))
                return dossierBase;
            try
            {
                return Path.GetFullPath(Path.Combine(dossierBase, chemin.Trim()));
            }
            catch (Exception)
            {
                return dossierBase;
            }
        }

        /// <summary>Place un dialogue de fichier sur le fichier actuellement saisi.</summary>
        public static void PreparerDialogue(FileDialog dlg, string dossierBase, string chemin)
        {
            string abs = CheminAbsolu(dossierBase, chemin);
            if (Directory.Exists(abs))
            {
                dlg.InitialDirectory = abs;
                return;
            }
            string dossier = Path.GetDirectoryName(abs);
            if (dossier != null && Directory.Exists(dossier))
                dlg.InitialDirectory = dossier;
            else
                dlg.InitialDirectory = dossierBase;
            dlg.FileName = Path.GetFileName(abs);
        }
    }
}
