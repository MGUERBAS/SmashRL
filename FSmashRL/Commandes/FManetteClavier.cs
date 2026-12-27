using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Options de manette_clavier.py. Ouverte depuis le bouton correspondant de FSmashRL ;
    /// après « Lancer », FSmashRL lit <see cref="Arguments"/> et démarre le script.
    /// </summary>
    public partial class FManetteClavier : Form
    {
        public const string Script = "manette_clavier.py";

        private readonly string dossierSmashRL;

        /// <summary>Arguments à passer au script (remplis au clic sur « Lancer »).</summary>
        public List<string> Arguments { get; private set; } = new List<string>();

        public FManetteClavier(string dossierSmashRL)
        {
            InitializeComponent();
            this.dossierSmashRL = dossierSmashRL;
            cboPlayer.SelectedIndex = 0;
            MettreAJourApercu();
        }

        // Valeur passée au script pour chaque ligne de cboPlayer (même ordre que Items).
        private static readonly string[] valeursPlayer = { "1", "2" };

        private List<string> ConstruireArguments()
        {
            List<string> args = new List<string>();
            if (numTilt.Value != new decimal(new int[] { 5, 0, 0, 65536 }))
            {
                args.Add("--tilt");
                args.Add(Outils.Nombre(numTilt.Value));
            }
            if (numInstance.Value != new decimal(new int[] { 0, 0, 0, 0 }))
            {
                args.Add("--instance");
                args.Add(Outils.Nombre(numInstance.Value));
            }
            if (cboPlayer.SelectedIndex > 0)
            {
                args.Add("--player");
                args.Add(valeursPlayer[cboPlayer.SelectedIndex]);
            }
            if (chkList.Checked)
                args.Add("--list");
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
