using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Fenêtre principale : un bouton par script SmashRL, une console par script lancé.
    /// Chaque bouton a son propre gestionnaire Click qui ouvre la form d'options
    /// de la commande (FMainPy, FTrainImitation...) puis lance le script.
    /// </summary>
    public partial class FSmashRL : Form
    {
        private readonly AppSettings settings;
        private readonly List<ConsoleView> consoles = new List<ConsoleView>();
        private FConsoles fenetreConsoles;
        private bool chargement = true;
        private bool quitterALaFin; // ferme FSmashRL quand les scripts ont fini de sauvegarder

        public FSmashRL()
        {
            InitializeComponent();
            settings = AppSettings.Charger();
        }

        private void FSmashRL_Load(object sender, EventArgs e)
        {
            mnuAfficherConsoles.Checked = settings.ConsolesVisibles;
            mnuConsolesSeparees.Checked = settings.ConsolesDansFenetreSeparee;
            mnuConsoleExterne.Checked = settings.ConsoleWindowsExterne;
            chargement = false;
            AppliquerAffichageConsoles();
            MettreAJourStatut();
            if (!File.Exists(Path.Combine(settings.DossierSmashRL, "main.py")))
                MessageBox.Show(this, "main.py introuvable dans " + settings.DossierSmashRL +
                    ".\nIndique le dossier SmashRL dans Fichier > Paramètres.", Text,
                    MessageBoxButtons.OK, MessageBoxIcon.Warning);
        }

        // ------------------------------------------------------------------ //
        //  Lancement des scripts                                              //
        // ------------------------------------------------------------------ //

        /// <summary>Lance un script .py (via py -3.13 -u) ou .bat (via cmd /c).</summary>
        private void LancerScript(string titre, string script, List<string> arguments)
        {
            string dossier = settings.DossierSmashRL;
            if (!File.Exists(Path.Combine(dossier, script)))
            {
                MessageBox.Show(this, script + " introuvable dans " + dossier + ".", Text,
                                MessageBoxButtons.OK, MessageBoxIcon.Error);
                return;
            }

            string fichier;
            List<string> args = new List<string>();
            Encoding encodage;
            if (script.EndsWith(".bat", StringComparison.OrdinalIgnoreCase))
            {
                // Chemin relatif (dossier de travail = SmashRL) : évite les guillemets avec cmd /c.
                fichier = "cmd.exe";
                args.Add("/c");
                args.Add(script.Replace('/', '\\'));
                encodage = Encoding.GetEncoding(CultureInfo.CurrentCulture.TextInfo.OEMCodePage);
            }
            else
            {
                fichier = settings.Python;
                args.AddRange(settings.PythonArgs.Split(' ', StringSplitOptions.RemoveEmptyEntries));
                args.Add("-u");
                args.Add(script);
                encodage = new UTF8Encoding(false);
            }
            args.AddRange(arguments);

            if (settings.ConsoleWindowsExterne)
            {
                LancerDansConsoleExterne(titre, fichier, args, dossier);
                return;
            }

            ScriptProcess process = new ScriptProcess(fichier, args, dossier, encodage);
            ConsoleView console = new ConsoleView(titre, process);
            console.DemandeDetacher += Console_DemandeDetacher;
            console.DemandeFermer += Console_DemandeFermer;
            console.EtatChange += Console_EtatChange;
            consoles.Add(console);
            quitterALaFin = false;
            AjouterOnglet(console);
            try
            {
                process.Demarrer();
            }
            catch (Exception ex)
            {
                MessageBox.Show(this, "Impossible de lancer " + fichier + " :\n" + ex.Message +
                    "\n\nVérifie la commande Python dans Fichier > Paramètres.", Text,
                    MessageBoxButtons.OK, MessageBoxIcon.Error);
                FermerConsole(console);
                return;
            }
            if (!settings.ConsolesVisibles)
            {
                mnuAfficherConsoles.Checked = true; // montre la console du script qu'on vient de lancer
            }
            MettreAJourStatut();
        }

        /// <summary>Repli : vraie fenêtre cmd (utile si un script exige une vraie console).</summary>
        private void LancerDansConsoleExterne(string titre, string fichier, List<string> args, string dossier)
        {
            string commande = Outils.Citer(fichier) + " " + Outils.Joindre(args);
            ProcessStartInfo psi = new ProcessStartInfo("cmd.exe")
            {
                UseShellExecute = true,
                WorkingDirectory = dossier,
                Arguments = "/k \"title " + titre + " & " + commande + "\"",
            };
            try
            {
                Process.Start(psi);
            }
            catch (Exception ex)
            {
                MessageBox.Show(this, ex.Message, Text, MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        // ------------------------------------------------------------------ //
        //  Consoles : onglets, fenêtre séparée, détachement                   //
        // ------------------------------------------------------------------ //

        private TabControl OngletsCibles
        {
            get { return fenetreConsoles != null ? fenetreConsoles.Onglets : tabConsoles; }
        }

        private void AjouterOnglet(ConsoleView console)
        {
            console.EstDetachee = false;
            console.Dock = DockStyle.Fill;
            TabPage page = new TabPage(TitreOnglet(console));
            page.Tag = console;
            page.Controls.Add(console);
            OngletsCibles.TabPages.Add(page);
            OngletsCibles.SelectedTab = page;
            console.FocusSaisie();
        }

        private static string TitreOnglet(ConsoleView console)
        {
            if (!console.Termine)
                return "▶ " + console.Titre;
            return (console.CodeSortie == 0 ? "✓ " : "✗ ") + console.Titre;
        }

        /// <summary>Retire la console de son parent actuel (onglet ou FConsole).</summary>
        private void RetirerDeSonParent(ConsoleView console)
        {
            if (console.Parent is TabPage page)
            {
                page.Controls.Remove(console);
                if (page.Parent is TabControl onglets)
                    onglets.TabPages.Remove(page);
                page.Dispose();
            }
            else if (console.FindForm() is FConsole fc)
            {
                fc.FermetureDefinitive = true;
                fc.Close(); // FConsole_FormClosing retire la console
                fc.Dispose();
            }
        }

        private void Console_DemandeDetacher(object sender, EventArgs e)
        {
            ConsoleView console = (ConsoleView)sender;
            if (console.EstDetachee)
            {
                // Rattacher : fermer la FConsole remet la console dans les onglets.
                console.FindForm()?.Close();
                return;
            }
            RetirerDeSonParent(console);
            FConsole fenetre = new FConsole(console);
            fenetre.Rattacher += FConsole_Rattacher;
            console.EstDetachee = true;
            fenetre.Show(this);
        }

        private void FConsole_Rattacher(object sender, EventArgs e)
        {
            FConsole fenetre = (FConsole)sender;
            if (!fenetre.Console.IsDisposed)
                AjouterOnglet(fenetre.Console);
            BeginInvoke(new Action(fenetre.Dispose));
        }

        private void Console_DemandeFermer(object sender, EventArgs e)
        {
            ConsoleView console = (ConsoleView)sender;
            if (console.Process.ArretDemande && console.Process.EnCours)
            {
                if (!console.ConfirmerArretForce())
                {
                    console.FermerALaFin = true;
                    return;
                }
            }
            else if (console.Process.EnCours)
            {
                DialogResult r = MessageBox.Show(this, "« " + console.Titre + " » tourne encore. L'arrêter et fermer sa console ?",
                                                 Text, MessageBoxButtons.YesNo, MessageBoxIcon.Question);
                if (r != DialogResult.Yes)
                    return;
                if (console.DemanderArret())
                {
                    console.FermerALaFin = true; // fermée par Console_EtatChange après la sauvegarde
                    return;
                }
            }
            FermerConsole(console);
        }

        private void FermerConsole(ConsoleView console)
        {
            console.Process.Arreter();
            RetirerDeSonParent(console);
            consoles.Remove(console);
            console.Dispose();
            MettreAJourStatut();
        }

        private void Console_EtatChange(object sender, EventArgs e)
        {
            ConsoleView console = (ConsoleView)sender;
            if (console.Parent is TabPage page)
                page.Text = TitreOnglet(console);
            else if (console.FindForm() is FConsole fc)
                fc.Text = TitreOnglet(console);
            if (console.FermerALaFin)
                FermerConsole(console);
            MettreAJourStatut();
            if (quitterALaFin && !consoles.Any(c => c.Process.EnCours))
                BeginInvoke(new Action(Close));
        }

        private void AppliquerAffichageConsoles()
        {
            bool separees = settings.ConsolesDansFenetreSeparee;
            bool visibles = settings.ConsolesVisibles;

            if (separees && fenetreConsoles == null)
            {
                fenetreConsoles = new FConsoles();
                fenetreConsoles.FermeeParUtilisateur += (s, e) => mnuConsolesSeparees.Checked = false;
                fenetreConsoles.Location = new System.Drawing.Point(Right - 40, Top + 40);
                DeplacerOnglets(tabConsoles, fenetreConsoles.Onglets);
            }
            else if (!separees && fenetreConsoles != null)
            {
                DeplacerOnglets(fenetreConsoles.Onglets, tabConsoles);
                fenetreConsoles.FermetureParProgramme = true;
                fenetreConsoles.Close();
                fenetreConsoles.Dispose();
                fenetreConsoles = null;
            }

            splitPrincipal.Panel2Collapsed = separees || !visibles;
            if (fenetreConsoles != null)
            {
                if (visibles && !fenetreConsoles.Visible)
                    fenetreConsoles.Show(this);
                else if (!visibles && fenetreConsoles.Visible)
                    fenetreConsoles.Hide();
            }
            // Les consoles détachées une par une suivent aussi « Afficher les consoles ».
            foreach (Form f in OwnedForms)
                if (f is FConsole)
                    f.Visible = visibles;
        }

        private static void DeplacerOnglets(TabControl source, TabControl destination)
        {
            TabPage[] pages = source.TabPages.Cast<TabPage>().ToArray();
            foreach (TabPage p in pages)
            {
                source.TabPages.Remove(p);
                destination.TabPages.Add(p);
            }
        }

        private void MettreAJourStatut()
        {
            int enCours = consoles.Count(c => c.Process.EnCours);
            lblStatut.Text = settings.DossierSmashRL + "   |   " + enCours + " script(s) en cours";
        }

        // ------------------------------------------------------------------ //
        //  Menus                                                              //
        // ------------------------------------------------------------------ //

        private void mnuOuvrirDossier_Click(object sender, EventArgs e)
        {
            if (Directory.Exists(settings.DossierSmashRL))
                Process.Start(new ProcessStartInfo("explorer.exe", "\"" + settings.DossierSmashRL + "\"") { UseShellExecute = true });
        }

        private void mnuParametres_Click(object sender, EventArgs e)
        {
            using (FParametres f = new FParametres(settings))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                {
                    settings.Sauver();
                    MettreAJourStatut();
                }
            }
        }

        private void mnuQuitter_Click(object sender, EventArgs e)
        {
            Close();
        }

        private void mnuAfficherConsoles_CheckedChanged(object sender, EventArgs e)
        {
            if (chargement)
                return;
            settings.ConsolesVisibles = mnuAfficherConsoles.Checked;
            settings.Sauver();
            AppliquerAffichageConsoles();
        }

        private void mnuConsolesSeparees_CheckedChanged(object sender, EventArgs e)
        {
            if (chargement)
                return;
            settings.ConsolesDansFenetreSeparee = mnuConsolesSeparees.Checked;
            settings.Sauver();
            AppliquerAffichageConsoles();
        }

        private void mnuToutRattacher_Click(object sender, EventArgs e)
        {
            foreach (Form f in OwnedForms)
                if (f is FConsole)
                    f.Close();
        }

        private void mnuFermerTerminees_Click(object sender, EventArgs e)
        {
            foreach (ConsoleView c in consoles.Where(c => !c.Process.EnCours).ToList())
                FermerConsole(c);
        }

        private void mnuConsoleExterne_CheckedChanged(object sender, EventArgs e)
        {
            if (chargement)
                return;
            settings.ConsoleWindowsExterne = mnuConsoleExterne.Checked;
            settings.Sauver();
        }

        private void mnuArreterTout_Click(object sender, EventArgs e)
        {
            foreach (ConsoleView c in consoles)
                c.DemanderArret();
        }

        private void FSmashRL_FormClosing(object sender, FormClosingEventArgs e)
        {
            int enCours = consoles.Count(c => c.Process.EnCours);
            if (enCours > 0)
            {
                string question = quitterALaFin
                    ? enCours + " script(s) n'ont pas fini de s'arrêter. Quitter quand même, sans attendre la sauvegarde ?"
                    : enCours + " script(s) tournent encore. Les arrêter et quitter ?";
                DialogResult r = MessageBox.Show(this, question, Text, MessageBoxButtons.YesNo, MessageBoxIcon.Warning);
                if (r != DialogResult.Yes)
                {
                    e.Cancel = true;
                    return;
                }
                if (!quitterALaFin)
                {
                    int sauvegardes = 0;
                    foreach (ConsoleView c in consoles)
                        if (c.DemanderArret())
                            sauvegardes++;
                    if (sauvegardes > 0)
                    {
                        // On reste ouvert le temps de la sauvegarde : Console_EtatChange refermera.
                        quitterALaFin = true;
                        e.Cancel = true;
                        lblStatut.Text = "Sauvegarde en cours, FSmashRL se fermera ensuite...";
                        return;
                    }
                }
            }
            foreach (ConsoleView c in consoles.ToList())
                c.Process.Arreter();
            if (fenetreConsoles != null)
                fenetreConsoles.FermetureParProgramme = true;
            foreach (Form f in OwnedForms)
                if (f is FConsole fc)
                    fc.FermetureDefinitive = true;
        }

        // ------------------------------------------------------------------ //
        //  Boutons : un gestionnaire par commande                             //
        // ------------------------------------------------------------------ //

        private void btnMainPy_Click(object sender, EventArgs e)
        {
            using (FMainPy f = new FMainPy(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("main.py", FMainPy.Script, f.Arguments);
            }
        }

        private void btnTrain_Click(object sender, EventArgs e)
        {
            using (FTrain f = new FTrain(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Entraînement PPO", FTrain.Script, f.Arguments);
            }
        }

        private void btnTrainImitation_Click(object sender, EventArgs e)
        {
            using (FTrainImitation f = new FTrainImitation(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Imitation (behavior cloning)", FTrainImitation.Script, f.Arguments);
            }
        }

        private void btnRecordHumanPlay_Click(object sender, EventArgs e)
        {
            using (FRecordHumanPlay f = new FRecordHumanPlay(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Enregistrer mes parties", FRecordHumanPlay.Script, f.Arguments);
            }
        }

        private void btnPreparerInstances_Click(object sender, EventArgs e)
        {
            using (FPreparerInstances f = new FPreparerInstances(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Préparer les instances", FPreparerInstances.Script, f.Arguments);
            }
        }

        private void btnLancerRyujinx_Click(object sender, EventArgs e)
        {
            using (FLancerRyujinx f = new FLancerRyujinx(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Lancer N Ryujinx", FLancerRyujinx.Script, f.Arguments);
            }
        }

        private void btnManetteClavier_Click(object sender, EventArgs e)
        {
            using (FManetteClavier f = new FManetteClavier(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Manette au clavier", FManetteClavier.Script, f.Arguments);
            }
        }

        private void btnDiagHurtbox_Click(object sender, EventArgs e)
        {
            using (FDiagHurtbox f = new FDiagHurtbox(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Hurtbox", FDiagHurtbox.Script, f.Arguments);
            }
        }

        private void btnDiagHitbox_Click(object sender, EventArgs e)
        {
            LancerScript("Hitbox", "diag_hitbox.py", new List<string>());
        }

        private void btnDiagProjectilesV16_Click(object sender, EventArgs e)
        {
            LancerScript("Projectiles v16", "diag_projectiles_v16.py", new List<string>());
        }

        private void btnDiagFrameData_Click(object sender, EventArgs e)
        {
            LancerScript("Frame data v19", "diag_frame_data.py", new List<string>());
        }

        private void btnDiagTechniques_Click(object sender, EventArgs e)
        {
            LancerScript("Techniques", "diag_techniques.py", new List<string>());
        }

        private void btnDiagReadProjectiles_Click(object sender, EventArgs e)
        {
            LancerScript("Lecture des projectiles", "diag_read_projectiles.py", new List<string>());
        }

        private void btnDiagScanProjectiles_Click(object sender, EventArgs e)
        {
            LancerScript("IDs des projectiles", "diag_scan_projectiles.py", new List<string>());
        }

        private void btnDiagLiveMod_Click(object sender, EventArgs e)
        {
            LancerScript("Live du mod", "diag_live_mod.py", new List<string>());
        }

        private void btnDiagLive_Click(object sender, EventArgs e)
        {
            LancerScript("Live", "diag_live.py", new List<string>());
        }

        private void btnDiagMotionKind_Click(object sender, EventArgs e)
        {
            LancerScript("Motion kind", "diag_motion_kind.py", new List<string>());
        }

        private void btnDiagTestShieldMapping_Click(object sender, EventArgs e)
        {
            LancerScript("Mapping du bouclier", "diag_test_shield_mapping.py", new List<string>());
        }

        private void btnDiagLogPositions_Click(object sender, EventArgs e)
        {
            LancerScript("Journal des positions", "diag_log_positions.py", new List<string>());
        }

        private void btnDiagFindAllCandidates_Click(object sender, EventArgs e)
        {
            LancerScript("Copies du mod en mémoire", "diag_find_all_candidates.py", new List<string>());
        }

        private void btnExtractAcmdHitboxes_Click(object sender, EventArgs e)
        {
            using (FExtractAcmdHitboxes f = new FExtractAcmdHitboxes(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Hitbox ACMD", FExtractAcmdHitboxes.Script, f.Arguments);
            }
        }

        private void btnExtractHurtboxes_Click(object sender, EventArgs e)
        {
            using (FExtractHurtboxes f = new FExtractHurtboxes(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Hurtboxes (vl.prc)", FExtractHurtboxes.Script, f.Arguments);
            }
        }

        private void btnExtractCharacterTraits_Click(object sender, EventArgs e)
        {
            using (FExtractCharacterTraits f = new FExtractCharacterTraits(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Traits des persos", FExtractCharacterTraits.Script, f.Arguments);
            }
        }

        private void btnScrapeUltimateFrameData_Click(object sender, EventArgs e)
        {
            using (FScrapeUltimateFrameData f = new FScrapeUltimateFrameData(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Frame data", FScrapeUltimateFrameData.Script, f.Arguments);
            }
        }

        private void btnSsbwikiScraper_Click(object sender, EventArgs e)
        {
            using (FSsbwikiScraper f = new FSsbwikiScraper(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Notes ssbwiki", FSsbwikiScraper.Script, f.Arguments);
            }
        }

        private void btnScrapeSsbwikiTechniques_Click(object sender, EventArgs e)
        {
            using (FScrapeSsbwikiTechniques f = new FScrapeSsbwikiTechniques(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Techniques ssbwiki", FScrapeSsbwikiTechniques.Script, f.Arguments);
            }
        }

        private void btnScrapeSmashtucesFr_Click(object sender, EventArgs e)
        {
            using (FScrapeSmashtucesFr f = new FScrapeSmashtucesFr(settings.DossierSmashRL))
            {
                if (f.ShowDialog(this) == DialogResult.OK)
                    LancerScript("Smashtuces FR", FScrapeSmashtucesFr.Script, f.Arguments);
            }
        }
    }
}
