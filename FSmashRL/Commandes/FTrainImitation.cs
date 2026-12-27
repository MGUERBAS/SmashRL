using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Options de train_imitation.py. Ouverte depuis le bouton correspondant de FSmashRL ;
    /// après « Lancer », FSmashRL lit <see cref="Arguments"/> et démarre le script.
    /// </summary>
    public partial class FTrainImitation : Form
    {
        public const string Script = "train_imitation.py";

        private readonly string dossierSmashRL;

        /// <summary>Arguments à passer au script (remplis au clic sur « Lancer »).</summary>
        public List<string> Arguments { get; private set; } = new List<string>();

        public FTrainImitation(string dossierSmashRL)
        {
            InitializeComponent();
            this.dossierSmashRL = dossierSmashRL;

            MettreAJourApercu();
        }

        private List<string> ConstruireArguments()
        {
            List<string> args = new List<string>();
            if (txtData.Text.Trim() != "")
            {
                args.Add("--data");
                args.Add(txtData.Text.Trim());
            }
            if (txtConfig.Text.Trim() != "" && txtConfig.Text.Trim() != "config/default.yaml")
            {
                args.Add("--config");
                args.Add(txtConfig.Text.Trim());
            }
            if (numEpochs.Value != new decimal(new int[] { 20, 0, 0, 0 }))
            {
                args.Add("--epochs");
                args.Add(Outils.Nombre(numEpochs.Value));
            }
            if (numLr.Value != new decimal(new int[] { 3, 0, 0, 262144 }))
            {
                args.Add("--lr");
                args.Add(Outils.Nombre(numLr.Value));
            }
            if (numValFraction.Value != new decimal(new int[] { 15, 0, 0, 131072 }))
            {
                args.Add("--val-fraction");
                args.Add(Outils.Nombre(numValFraction.Value));
            }
            if (numButtonLossWeight.Value != new decimal(new int[] { 10, 0, 0, 65536 }))
            {
                args.Add("--button-loss-weight");
                args.Add(Outils.Nombre(numButtonLossWeight.Value));
            }
            if (numStickLossWeight.Value != new decimal(new int[] { 10, 0, 0, 65536 }))
            {
                args.Add("--stick-loss-weight");
                args.Add(Outils.Nombre(numStickLossWeight.Value));
            }
            if (numSaveEvery.Value != new decimal(new int[] { 5, 0, 0, 0 }))
            {
                args.Add("--save-every");
                args.Add(Outils.Nombre(numSaveEvery.Value));
            }
            if (txtInitFrom.Text.Trim() != "" && txtInitFrom.Text.Trim() != "latest")
            {
                args.Add("--init-from");
                args.Add(txtInitFrom.Text.Trim());
            }
            if (cboTrain.SelectedItem != null && cboTrain.SelectedItem.ToString() != "actor")
            {
                args.Add("--train");
                args.Add(cboTrain.SelectedItem.ToString());
            }
            if (txtOutDir.Text.Trim() != "" && txtOutDir.Text.Trim() != "models/imitation/")
            {
                args.Add("--out-dir");
                args.Add(txtOutDir.Text.Trim());
            }
            if (chkNoInstall.Checked)
                args.Add("--no-install");
            if (chkLegacy.Checked)
                args.Add("--legacy");
            if (chkLegacyShieldIsGrab.Checked)
                args.Add("--legacy-shield-is-grab");
            return args;
        }

        private bool Valider()
        {
            if (txtData.Text.Trim() == "")
            {
                MessageBox.Show(this, "Le champ « Dossier des .npz (--data) » est obligatoire.", Text, MessageBoxButtons.OK, MessageBoxIcon.Warning);
                txtData.Focus();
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

        private void btnParcourirData_Click(object sender, EventArgs e)
        {
            using (FolderBrowserDialog dlg = new FolderBrowserDialog())
            {
                dlg.InitialDirectory = Outils.CheminAbsolu(dossierSmashRL, txtData.Text);
                if (dlg.ShowDialog(this) == DialogResult.OK)
                    txtData.Text = Outils.CheminRelatif(dossierSmashRL, dlg.SelectedPath);
            }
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
