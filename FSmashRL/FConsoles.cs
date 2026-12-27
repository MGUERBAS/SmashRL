using System;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Fenêtre fille qui regroupe toutes les consoles (option
    /// Affichage > Consoles dans une fenêtre séparée). La fermer remet les
    /// consoles dans la fenêtre principale.
    /// </summary>
    public partial class FConsoles : Form
    {
        public TabControl Onglets
        {
            get { return tabConsoles; }
        }

        /// <summary>Mis à true par FSmashRL quand il ferme lui-même la fenêtre.</summary>
        [System.ComponentModel.DesignerSerializationVisibility(System.ComponentModel.DesignerSerializationVisibility.Hidden)]
        public bool FermetureParProgramme { get; set; }

        /// <summary>L'utilisateur a fermé la fenêtre avec la croix.</summary>
        public event EventHandler FermeeParUtilisateur;

        public FConsoles()
        {
            InitializeComponent();
        }

        private void FConsoles_FormClosing(object sender, FormClosingEventArgs e)
        {
            if (!FermetureParProgramme && e.CloseReason == CloseReason.UserClosing)
            {
                e.Cancel = true; // FSmashRL déplace les onglets puis ferme
                FermeeParUtilisateur?.Invoke(this, EventArgs.Empty);
            }
        }
    }
}
