using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Options de extract_acmd_hitboxes.py. Ouverte depuis le bouton correspondant de FSmashRL ;
    /// après « Lancer », FSmashRL lit <see cref="Arguments"/> et démarre le script.
    /// </summary>
    public partial class FExtractAcmdHitboxes : Form
    {
        public const string Script = "extract_acmd_hitboxes.py";

        private readonly string dossierSmashRL;

        /// <summary>Arguments à passer au script (remplis au clic sur « Lancer »).</summary>
        public List<string> Arguments { get; private set; } = new List<string>();

        public FExtractAcmdHitboxes(string dossierSmashRL)
        {
            InitializeComponent();
            this.dossierSmashRL = dossierSmashRL;

            MettreAJourApercu();
        }

        private List<string> ConstruireArguments()
        {
            List<string> args = new List<string>();
            if (txtScripts.Text.Trim() != "")
            {
                args.Add("--scripts");
                args.Add(txtScripts.Text.Trim());
            }
            if (txtMotionLists.Text.Trim() != "")
            {
                args.Add("--motion-lists");
                args.Add(txtMotionLists.Text.Trim());
            }
            if (txtLuaConst.Text.Trim() != "")
            {
                args.Add("--lua-const");
                args.Add(txtLuaConst.Text.Trim());
            }
            if (txtOut.Text.Trim() != "")
            {
                args.Add("--out");
                args.Add(txtOut.Text.Trim());
            }
            return args;
        }

        private bool Valider()
        {
            if (txtScripts.Text.Trim() == "")
            {
                MessageBox.Show(this, "Le champ « Dossier smashline/ (--scripts) » est obligatoire.", Text, MessageBoxButtons.OK, MessageBoxIcon.Warning);
                txtScripts.Focus();
                return false;
            }
            if (txtMotionLists.Text.Trim() == "")
            {
                MessageBox.Show(this, "Le champ « Dossier fighter/ (--motion-lists) » est obligatoire.", Text, MessageBoxButtons.OK, MessageBoxIcon.Warning);
                txtMotionLists.Focus();
                return false;
            }
            if (txtLuaConst.Text.Trim() == "")
            {
                MessageBox.Show(this, "Le champ « lua_const.rs (--lua-const) » est obligatoire.", Text, MessageBoxButtons.OK, MessageBoxIcon.Warning);
                txtLuaConst.Focus();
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

        private void btnParcourirScripts_Click(object sender, EventArgs e)
        {
            using (FolderBrowserDialog dlg = new FolderBrowserDialog())
            {
                dlg.InitialDirectory = Outils.CheminAbsolu(dossierSmashRL, txtScripts.Text);
                if (dlg.ShowDialog(this) == DialogResult.OK)
                    txtScripts.Text = Outils.CheminRelatif(dossierSmashRL, dlg.SelectedPath);
            }
        }

        private void btnParcourirMotionLists_Click(object sender, EventArgs e)
        {
            using (FolderBrowserDialog dlg = new FolderBrowserDialog())
            {
                dlg.InitialDirectory = Outils.CheminAbsolu(dossierSmashRL, txtMotionLists.Text);
                if (dlg.ShowDialog(this) == DialogResult.OK)
                    txtMotionLists.Text = Outils.CheminRelatif(dossierSmashRL, dlg.SelectedPath);
            }
        }

        private void btnParcourirLuaConst_Click(object sender, EventArgs e)
        {
            using (OpenFileDialog dlg = new OpenFileDialog())
            {
                dlg.Filter = "Rust (*.rs)|*.rs|Tous les fichiers|*.*";
                Outils.PreparerDialogue(dlg, dossierSmashRL, txtLuaConst.Text);
                if (dlg.ShowDialog(this) == DialogResult.OK)
                    txtLuaConst.Text = Outils.CheminRelatif(dossierSmashRL, dlg.FileName);
            }
        }

        private void btnParcourirOut_Click(object sender, EventArgs e)
        {
            using (SaveFileDialog dlg = new SaveFileDialog())
            {
                dlg.Filter = "JSON (*.json)|*.json";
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
