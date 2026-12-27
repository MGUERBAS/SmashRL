using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Options de scrape_ultimate_frame_data.py. Ouverte depuis le bouton correspondant de FSmashRL ;
    /// après « Lancer », FSmashRL lit <see cref="Arguments"/> et démarre le script.
    /// </summary>
    public partial class FScrapeUltimateFrameData : Form
    {
        public const string Script = "scrape_ultimate_frame_data.py";

        private readonly string dossierSmashRL;

        /// <summary>Arguments à passer au script (remplis au clic sur « Lancer »).</summary>
        public List<string> Arguments { get; private set; } = new List<string>();

        public FScrapeUltimateFrameData(string dossierSmashRL)
        {
            InitializeComponent();
            this.dossierSmashRL = dossierSmashRL;

            MettreAJourApercu();
        }

        private List<string> ConstruireArguments()
        {
            List<string> args = new List<string>();
            if (txtUrl.Text.Trim() != "")
                args.Add(txtUrl.Text.Trim());
            if (txtOut.Text.Trim() != "" && txtOut.Text.Trim() != "config/characters.yaml")
            {
                args.Add("--out");
                args.Add(txtOut.Text.Trim());
            }
            if (chkApply.Checked)
                args.Add("--apply");
            return args;
        }

        private bool Valider()
        {
            if (txtUrl.Text.Trim() == "")
            {
                MessageBox.Show(this, "Le champ « URL » est obligatoire.", Text, MessageBoxButtons.OK, MessageBoxIcon.Warning);
                txtUrl.Focus();
                return false;
            }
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
