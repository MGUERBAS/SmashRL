using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Options de extract_character_traits.py. Ouverte depuis le bouton correspondant de FSmashRL ;
    /// après « Lancer », FSmashRL lit <see cref="Arguments"/> et démarre le script.
    /// </summary>
    public partial class FExtractCharacterTraits : Form
    {
        public const string Script = "extract_character_traits.py";

        private readonly string dossierSmashRL;

        /// <summary>Arguments à passer au script (remplis au clic sur « Lancer »).</summary>
        public List<string> Arguments { get; private set; } = new List<string>();

        public FExtractCharacterTraits(string dossierSmashRL)
        {
            InitializeComponent();
            this.dossierSmashRL = dossierSmashRL;

            MettreAJourApercu();
        }

        private List<string> ConstruireArguments()
        {
            List<string> args = new List<string>();
            if (txtIn.Text.Trim() != "" && txtIn.Text.Trim() != "config/characters.yaml")
            {
                args.Add("--in");
                args.Add(txtIn.Text.Trim());
            }
            if (txtOut.Text.Trim() != "")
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

        private void btnParcourirIn_Click(object sender, EventArgs e)
        {
            using (OpenFileDialog dlg = new OpenFileDialog())
            {
                dlg.Filter = "YAML (*.yaml)|*.yaml";
                Outils.PreparerDialogue(dlg, dossierSmashRL, txtIn.Text);
                if (dlg.ShowDialog(this) == DialogResult.OK)
                    txtIn.Text = Outils.CheminRelatif(dossierSmashRL, dlg.FileName);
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
