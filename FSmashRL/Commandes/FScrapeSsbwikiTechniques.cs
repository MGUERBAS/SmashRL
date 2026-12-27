using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Options de scrape_ssbwiki_techniques.py. Ouverte depuis le bouton correspondant de FSmashRL ;
    /// après « Lancer », FSmashRL lit <see cref="Arguments"/> et démarre le script.
    /// </summary>
    public partial class FScrapeSsbwikiTechniques : Form
    {
        public const string Script = "scrape_ssbwiki_techniques.py";

        private readonly string dossierSmashRL;

        /// <summary>Arguments à passer au script (remplis au clic sur « Lancer »).</summary>
        public List<string> Arguments { get; private set; } = new List<string>();

        public FScrapeSsbwikiTechniques(string dossierSmashRL)
        {
            InitializeComponent();
            this.dossierSmashRL = dossierSmashRL;

            MettreAJourApercu();
        }

        private List<string> ConstruireArguments()
        {
            List<string> args = new List<string>();
            if (txtTechnique.Text.Trim() != "")
            {
                args.Add("--technique");
                args.Add(txtTechnique.Text.Trim());
            }
            if (chkAll.Checked)
                args.Add("--all");
            if (chkApply.Checked)
                args.Add("--apply");
            if (txtCharactersFile.Text.Trim() != "" && txtCharactersFile.Text.Trim() != "config/characters.yaml")
            {
                args.Add("--characters-file");
                args.Add(txtCharactersFile.Text.Trim());
            }
            if (txtOut.Text.Trim() != "" && txtOut.Text.Trim() != "config/techniques.yaml")
            {
                args.Add("--out");
                args.Add(txtOut.Text.Trim());
            }
            if (numDelay.Value != new decimal(new int[] { 10, 0, 0, 65536 }))
            {
                args.Add("--delay");
                args.Add(Outils.Nombre(numDelay.Value));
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

        private void btnParcourirCharactersFile_Click(object sender, EventArgs e)
        {
            using (OpenFileDialog dlg = new OpenFileDialog())
            {
                dlg.Filter = "YAML (*.yaml)|*.yaml";
                Outils.PreparerDialogue(dlg, dossierSmashRL, txtCharactersFile.Text);
                if (dlg.ShowDialog(this) == DialogResult.OK)
                    txtCharactersFile.Text = Outils.CheminRelatif(dossierSmashRL, dlg.FileName);
            }
        }

        private void btnParcourirOut_Click(object sender, EventArgs e)
        {
            using (SaveFileDialog dlg = new SaveFileDialog())
            {
                dlg.Filter = "YAML (*.yaml)|*.yaml";
                Outils.PreparerDialogue(dlg, dossierSmashRL, txtOut.Text);
                if (dlg.ShowDialog(this) == DialogResult.OK)
                    txtOut.Text = Outils.CheminRelatif(dossierSmashRL, dlg.FileName);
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
