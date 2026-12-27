using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Options de record_human_play.py. Ouverte depuis le bouton correspondant de FSmashRL ;
    /// après « Lancer », FSmashRL lit <see cref="Arguments"/> et démarre le script.
    /// </summary>
    public partial class FRecordHumanPlay : Form
    {
        public const string Script = "record_human_play.py";

        private readonly string dossierSmashRL;

        /// <summary>Arguments à passer au script (remplis au clic sur « Lancer »).</summary>
        public List<string> Arguments { get; private set; } = new List<string>();

        public FRecordHumanPlay(string dossierSmashRL)
        {
            InitializeComponent();
            this.dossierSmashRL = dossierSmashRL;

            MettreAJourApercu();
        }

        private List<string> ConstruireArguments()
        {
            List<string> args = new List<string>();
            if (txtConfig.Text.Trim() != "" && txtConfig.Text.Trim() != "config/default.yaml")
            {
                args.Add("--config");
                args.Add(txtConfig.Text.Trim());
            }
            if (txtOut.Text.Trim() != "")
            {
                args.Add("--out");
                args.Add(txtOut.Text.Trim());
            }
            if (numFlushEvery.Value != new decimal(new int[] { 18000, 0, 0, 0 }))
            {
                args.Add("--flush-every");
                args.Add(Outils.Nombre(numFlushEvery.Value));
            }
            if (chkTapJump.Checked)
                args.Add("--tap-jump");
            return args;
        }

        private bool Valider()
        {
            if (txtOut.Text.Trim() == "")
            {
                MessageBox.Show(this, "Le champ « Fichier de sortie (--out) » est obligatoire.", Text, MessageBoxButtons.OK, MessageBoxIcon.Warning);
                txtOut.Focus();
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

        private void btnParcourirConfig_Click(object sender, EventArgs e)
        {
            using (OpenFileDialog dlg = new OpenFileDialog())
            {
                dlg.Filter = "YAML (*.yaml)|*.yaml|Tous les fichiers|*.*";
                Outils.PreparerDialogue(dlg, dossierSmashRL, txtConfig.Text);
                if (dlg.ShowDialog(this) == DialogResult.OK)
                    txtConfig.Text = Outils.CheminRelatif(dossierSmashRL, dlg.FileName);
            }
        }

        private void btnParcourirOut_Click(object sender, EventArgs e)
        {
            using (SaveFileDialog dlg = new SaveFileDialog())
            {
                dlg.Filter = "NumPy (*.npz)|*.npz|Tous les fichiers|*.*";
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
