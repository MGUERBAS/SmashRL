using System;
using System.Collections.Generic;
using System.Drawing;
using System.Text;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Console intégrée d'un script : sortie en direct, zone de saisie (stdin),
    /// boutons Arrêter / Effacer / Détacher / Fermer. Elle peut vivre dans un
    /// onglet de FSmashRL, dans FConsoles ou seule dans une FConsole : FSmashRL
    /// la déplace d'un parent à l'autre sans la recréer.
    /// </summary>
    public class ConsoleView : UserControl
    {
        private const int TailleMax = 2_000_000;
        private static readonly Color CouleurSortie = Color.Gainsboro;
        private static readonly Color CouleurErreur = Color.FromArgb(255, 170, 110);
        private static readonly Color CouleurInfo = Color.FromArgb(120, 200, 255);

        private readonly ToolStrip barre = new ToolStrip();
        private readonly ToolStripLabel lblEtat = new ToolStripLabel();
        private readonly ToolStripButton btnArreter = new ToolStripButton("Arrêter");
        private readonly ToolStripButton btnEffacer = new ToolStripButton("Effacer");
        private readonly ToolStripButton btnDetacher = new ToolStripButton("Détacher");
        private readonly ToolStripButton btnFermer = new ToolStripButton("Fermer");
        private readonly RichTextBox rtbSortie = new RichTextBox();
        private readonly Panel pnlSaisie = new Panel();
        private readonly TextBox txtSaisie = new TextBox();
        private readonly Label lblInvite = new Label();
        private readonly Button btnEnvoyer = new Button();
        private readonly Timer timerAffichage = new Timer();

        // Texte reçu du process, en attente d'affichage (rempli par un autre thread).
        private readonly List<KeyValuePair<string, bool>> enAttente = new List<KeyValuePair<string, bool>>();
        private readonly object verrou = new object();
        private bool estDetachee;

        public ScriptProcess Process { get; }
        public string Titre { get; }

        /// <summary>L'utilisateur demande à détacher / rattacher cette console.</summary>
        public event EventHandler DemandeDetacher;
        /// <summary>L'utilisateur demande à fermer cette console.</summary>
        public event EventHandler DemandeFermer;
        /// <summary>Le script s'est terminé (pour mettre à jour le titre de l'onglet).</summary>
        public event EventHandler EtatChange;

        [System.ComponentModel.DesignerSerializationVisibility(System.ComponentModel.DesignerSerializationVisibility.Hidden)]
        public bool EstDetachee
        {
            get { return estDetachee; }
            set
            {
                estDetachee = value;
                btnDetacher.Text = value ? "Rattacher" : "Détacher";
            }
        }

        public bool Termine { get; private set; }
        public int CodeSortie { get; private set; }

        /// <summary>Fermer cette console dès que le script aura fini de sauvegarder.</summary>
        [System.ComponentModel.DesignerSerializationVisibility(System.ComponentModel.DesignerSerializationVisibility.Hidden)]
        public bool FermerALaFin { get; set; }

        public ConsoleView(string titre, ScriptProcess process)
        {
            Titre = titre;
            Process = process;

            barre.GripStyle = ToolStripGripStyle.Hidden;
            barre.Items.AddRange(new ToolStripItem[] { lblEtat, new ToolStripSeparator(), btnArreter, btnEffacer, btnDetacher, btnFermer });
            btnArreter.Click += btnArreter_Click;
            btnEffacer.Click += (s, e) => rtbSortie.Clear();
            btnDetacher.Click += (s, e) => DemandeDetacher?.Invoke(this, EventArgs.Empty);
            btnFermer.Click += (s, e) => DemandeFermer?.Invoke(this, EventArgs.Empty);
            lblEtat.Text = "En cours";

            rtbSortie.Dock = DockStyle.Fill;
            rtbSortie.ReadOnly = true;
            rtbSortie.BackColor = Color.FromArgb(12, 12, 12);
            rtbSortie.ForeColor = CouleurSortie;
            rtbSortie.Font = new Font("Consolas", 9.75F);
            rtbSortie.BorderStyle = BorderStyle.None;
            rtbSortie.HideSelection = false;
            rtbSortie.DetectUrls = false;

            // Barre de saisie : ce qu'on tape ici est envoyé au script (stdin) avec Entrée.
            txtSaisie.Dock = DockStyle.Fill;
            txtSaisie.Font = new Font("Consolas", 11F);
            txtSaisie.BackColor = Color.FromArgb(40, 40, 40);
            txtSaisie.ForeColor = Color.White;
            txtSaisie.BorderStyle = BorderStyle.FixedSingle;
            txtSaisie.PlaceholderText = "Tape ici ta réponse au script puis Entrée";
            txtSaisie.KeyDown += txtSaisie_KeyDown;
            lblInvite.Text = "Saisie >";
            lblInvite.Dock = DockStyle.Left;
            lblInvite.AutoSize = false;
            lblInvite.Width = 70;
            lblInvite.TextAlign = ContentAlignment.MiddleCenter;
            lblInvite.ForeColor = Color.FromArgb(120, 200, 255);
            btnEnvoyer.Text = "Envoyer";
            btnEnvoyer.Dock = DockStyle.Right;
            btnEnvoyer.Width = 90;
            btnEnvoyer.Click += (s, e) => Envoyer();
            pnlSaisie.Dock = DockStyle.Bottom;
            pnlSaisie.BackColor = Color.FromArgb(25, 25, 25);
            pnlSaisie.Padding = new Padding(2);
            pnlSaisie.Height = txtSaisie.PreferredHeight + 8;
            pnlSaisie.Controls.Add(txtSaisie);
            pnlSaisie.Controls.Add(lblInvite);
            pnlSaisie.Controls.Add(btnEnvoyer);

            // Taper directement dans la zone noire envoie aussi vers la saisie.
            rtbSortie.KeyPress += rtbSortie_KeyPress;
            rtbSortie.KeyDown += rtbSortie_KeyDown;

            Controls.Add(rtbSortie);
            Controls.Add(pnlSaisie);
            Controls.Add(barre);

            // On affiche par paquets toutes les 50 ms : l'entraînement écrit beaucoup
            // et un Invoke par ligne gèlerait l'interface.
            timerAffichage.Interval = 50;
            timerAffichage.Tick += (s, e) => Vider();
            timerAffichage.Start();

            // Handle créé tout de suite : la fin du script peut arriver alors que la
            // console est masquée (jamais affichée), et BeginInvoke en a besoin.
            CreateHandle();

            Process.TexteRecu += Process_TexteRecu;
            Process.Termine += Process_Termine;
            Ajouter("> " + process.LigneDeCommande + Environment.NewLine, CouleurInfo);
        }

        private void btnArreter_Click(object sender, EventArgs e)
        {
            if (!Process.ArretDemande)
                DemanderArret();
            else if (ConfirmerArretForce())
                Process.Arreter();
        }

        /// <summary>Arrête le script en le laissant sauvegarder s'il sait le faire. True si on attend la sauvegarde.</summary>
        public bool DemanderArret()
        {
            bool dejaDemande = Process.ArretDemande;
            bool sauvegarde;
            try
            {
                sauvegarde = Process.DemanderArret();
            }
            catch (Exception ex)
            {
                Ajouter("[arrêt impossible à demander : " + ex.Message + "]" + Environment.NewLine, CouleurErreur);
                return true; // rien n'est tué : le script tourne encore
            }
            if (sauvegarde && !dejaDemande)
            {
                lblEtat.Text = "Sauvegarde et arrêt...";
                btnArreter.Text = "Forcer l'arrêt";
                Ajouter(Environment.NewLine + "[arrêt demandé : le script sauvegarde puis s'arrête]" + Environment.NewLine, CouleurInfo);
            }
            return sauvegarde;
        }

        /// <summary>Demande confirmation avant de tuer un script qui n'a peut-être pas fini de sauvegarder.</summary>
        public bool ConfirmerArretForce()
        {
            return MessageBox.Show(this, "« " + Titre + " » n'a pas fini de s'arrêter. Forcer l'arrêt ?\n" +
                                   "Si la ligne « Checkpoint sauvegardé » n'est pas encore affichée, la progression " +
                                   "depuis la dernière sauvegarde sera perdue.", "FSmashRL",
                                   MessageBoxButtons.YesNo, MessageBoxIcon.Warning,
                                   MessageBoxDefaultButton.Button2) == DialogResult.Yes;
        }

        private void Process_TexteRecu(string texte, bool erreur)
        {
            lock (verrou)
                enAttente.Add(new KeyValuePair<string, bool>(texte, erreur));
        }

        private void Process_Termine(int code)
        {
            if (IsDisposed || !IsHandleCreated)
                return;
            BeginInvoke(new Action(() =>
            {
                Vider();
                Termine = true;
                CodeSortie = code;
                lblEtat.Text = code == 0 ? "Terminé" : "Terminé (code " + code + ")";
                btnArreter.Enabled = false;
                Ajouter(Environment.NewLine + "[fin du script, code " + code + "]" + Environment.NewLine, CouleurInfo);
                EtatChange?.Invoke(this, EventArgs.Empty);
            }));
        }

        private void Vider()
        {
            List<KeyValuePair<string, bool>> paquet;
            lock (verrou)
            {
                if (enAttente.Count == 0)
                    return;
                paquet = new List<KeyValuePair<string, bool>>(enAttente);
                enAttente.Clear();
            }
            // Regroupe les morceaux consécutifs de même couleur.
            StringBuilder sb = new StringBuilder();
            bool? erreurCourante = null;
            foreach (KeyValuePair<string, bool> morceau in paquet)
            {
                if (erreurCourante.HasValue && erreurCourante.Value != morceau.Value)
                {
                    Ajouter(sb.ToString(), erreurCourante.Value ? CouleurErreur : CouleurSortie);
                    sb.Clear();
                }
                erreurCourante = morceau.Value;
                sb.Append(morceau.Key);
            }
            if (erreurCourante.HasValue)
                Ajouter(sb.ToString(), erreurCourante.Value ? CouleurErreur : CouleurSortie);
        }

        private void Ajouter(string texte, Color couleur)
        {
            // \r seul (barres de progression) : traité comme un retour à la ligne.
            texte = texte.Replace("\r\n", "\n").Replace('\r', '\n');
            if (texte.Length == 0)
                return;
            if (rtbSortie.TextLength > TailleMax)
            {
                rtbSortie.Select(0, rtbSortie.TextLength / 2);
                rtbSortie.SelectedText = "";
            }
            bool enBas = rtbSortie.SelectionStart >= rtbSortie.TextLength - 1;
            rtbSortie.SelectionStart = rtbSortie.TextLength;
            rtbSortie.SelectionLength = 0;
            rtbSortie.SelectionColor = couleur;
            rtbSortie.AppendText(texte);
            if (enBas)
            {
                rtbSortie.SelectionStart = rtbSortie.TextLength;
                rtbSortie.ScrollToCaret();
            }
        }

        private void txtSaisie_KeyDown(object sender, KeyEventArgs e)
        {
            if (e.KeyCode == Keys.Enter)
            {
                e.SuppressKeyPress = true;
                Envoyer();
            }
        }

        private void rtbSortie_KeyPress(object sender, KeyPressEventArgs e)
        {
            if (char.IsControl(e.KeyChar))
                return;
            e.Handled = true;
            txtSaisie.Focus();
            txtSaisie.AppendText(e.KeyChar.ToString());
        }

        private void rtbSortie_KeyDown(object sender, KeyEventArgs e)
        {
            if (e.KeyCode == Keys.Enter)
            {
                e.SuppressKeyPress = true;
                Envoyer();
                txtSaisie.Focus();
            }
        }

        /// <summary>Met le curseur dans la zone de saisie.</summary>
        public void FocusSaisie()
        {
            txtSaisie.Focus();
        }

        private void Envoyer()
        {
            string ligne = txtSaisie.Text;
            txtSaisie.Clear();
            if (!Process.EnCours)
            {
                Ajouter("[saisie ignorée : le script est déjà terminé]" + Environment.NewLine, CouleurErreur);
                return;
            }
            Ajouter(ligne + Environment.NewLine, CouleurInfo);
            if (!Process.EnvoyerLigne(ligne))
                Ajouter("[échec de l'envoi : le script n'accepte plus de saisie]" + Environment.NewLine, CouleurErreur);
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing)
            {
                timerAffichage.Dispose();
                Process.TexteRecu -= Process_TexteRecu;
                Process.Termine -= Process_Termine;
                Process.Dispose();
            }
            base.Dispose(disposing);
        }
    }
}
