using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Options de extract_hurtboxes.py. Ouverte depuis le bouton correspondant de FSmashRL ;
    /// après « Lancer », FSmashRL lit <see cref="Arguments"/> et démarre le script.
    /// </summary>
    public partial class FExtractHurtboxes : Form
    {
        public const string Script = "extract_hurtboxes.py";

        private readonly string dossierSmashRL;

        /// <summary>Arguments à passer au script (remplis au clic sur « Lancer »).</summary>
        public List<string> Arguments { get; private set; } = new List<string>();

        public FExtractHurtboxes(string dossierSmashRL)
        {
            InitializeComponent();
            this.dossierSmashRL = dossierSmashRL;

            MettreAJourApercu();
        }

        private List<string> ConstruireArguments()
        {
            List<string> args = new List<string>();
            foreach (string ligne in txtEntrees.Lines)
                if (ligne.Trim() != "")
                    args.Add(ligne.Trim());
            if (txtFighterDir.Text.Trim() != "")
            {
                args.Add("--fighter-dir");
                args.Add(txtFighterDir.Text.Trim());
            }
            return args;
        }

        private bool Valider()
        {
            return true;
        }

        private void MettreAJourApercu()
        {
            txtApercu.Text = Script + " " + Outils.Joindre(ConstruireArguments());
        }

        private void Option_Changed(object sender, EventArgs e)
        {
            MettreAJourApercu();
        }

        private void btnParcourirFighterDir_Click(object sender, EventArgs e)
        {
            using (FolderBrowserDialog dlg = new FolderBrowserDialog())
            {
                dlg.InitialDirectory = Outils.CheminAbsolu(dossierSmashRL, txtFighterDir.Text);
                if (dlg.ShowDialog(this) == DialogResult.OK)
                    txtFighterDir.Text = Outils.CheminRelatif(dossierSmashRL, dlg.SelectedPath);
            }
        }

        private void btnLancer_Click(object sender, EventArgs e)
        {
            if (!Valider())
                return;
            Arguments = ConstruireArguments();
            DialogResult = DialogResult.OK;
            Close();
        }
    }
}
