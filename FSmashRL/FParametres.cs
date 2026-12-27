using System;
using System.IO;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>Réglages : dossier SmashRL et commande Python.</summary>
    public partial class FParametres : Form
    {
        private readonly AppSettings settings;

        public FParametres(AppSettings settings)
        {
            InitializeComponent();
            this.settings = settings;
            txtDossier.Text = settings.DossierSmashRL;
            txtPython.Text = settings.Python;
            txtPythonArgs.Text = settings.PythonArgs;
        }

        private void btnParcourirDossier_Click(object sender, EventArgs e)
        {
            using (FolderBrowserDialog dlg = new FolderBrowserDialog())
            {
                dlg.InitialDirectory = txtDossier.Text;
                if (dlg.ShowDialog(this) == DialogResult.OK)
                    txtDossier.Text = dlg.SelectedPath;
            }
        }

        private void btnDetecter_Click(object sender, EventArgs e)
        {
            txtDossier.Text = AppSettings.DetecterDossierSmashRL();
        }

        private void btnOk_Click(object sender, EventArgs e)
        {
            if (!File.Exists(Path.Combine(txtDossier.Text.Trim(), "main.py")))
            {
                DialogResult r = MessageBox.Show(this, "main.py est introuvable dans ce dossier. Garder quand même ?",
                                                 Text, MessageBoxButtons.YesNo, MessageBoxIcon.Warning);
                if (r != DialogResult.Yes)
                    return;
            }
            if (txtPython.Text.Trim() == "")
            {
                MessageBox.Show(this, "Indique la commande Python (ex : py).", Text, MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }
            settings.DossierSmashRL = txtDossier.Text.Trim();
            settings.Python = txtPython.Text.Trim();
            settings.PythonArgs = txtPythonArgs.Text.Trim();
            DialogResult = DialogResult.OK;
            Close();
        }
    }
}
