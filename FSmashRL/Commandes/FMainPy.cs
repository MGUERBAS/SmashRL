using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Options de main.py. Ouverte depuis le bouton correspondant de FSmashRL ;
    /// après « Lancer », FSmashRL lit <see cref="Arguments"/> et démarre le script.
    /// </summary>
    public partial class FMainPy : Form
    {
        public const string Script = "main.py";

        private readonly string dossierSmashRL;

        /// <summary>Arguments à passer au script (remplis au clic sur « Lancer »).</summary>
        public List<string> Arguments { get; private set; } = new List<string>();

        public FMainPy(string dossierSmashRL)
        {
            InitializeComponent();
            this.dossierSmashRL = dossierSmashRL;
            cboMode.SelectedIndex = 1;
            MettreAJourApercu();
        }

        // Valeur passée au script pour chaque ligne de cboMode (même ordre que Items).
        private static readonly string[] valeursMode = { "", "train", "scan", "eval", "test", "monitor" };

        private List<string> ConstruireArguments()
        {
            List<string> args = new List<string>();
            if (cboMode.SelectedIndex >= 0 && valeursMode[cboMode.SelectedIndex] != "")
            {
                args.Add("--mode");
                args.Add(valeursMode[cboMode.SelectedIndex]);
            }
            if (txtConfig.Text.Trim() != "" && txtConfig.Text.Trim() != "config/default.yaml")
            {
                args.Add("--config");
                args.Add(txtConfig.Text.Trim());
            }
            if (chkStochastic.Checked)
                args.Add("--stochastic");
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
