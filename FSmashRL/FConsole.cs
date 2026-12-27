using System;
using System.Windows.Forms;

namespace SmashRLGui
{
    /// <summary>
    /// Fenêtre fille qui contient UNE console détachée. La fermer rattache la
    /// console dans la fenêtre principale (le script continue de tourner).
    /// </summary>
    public partial class FConsole : Form
    {
        public ConsoleView Console { get; }

        /// <summary>Levé à la fermeture : FSmashRL remet la console dans ses onglets.</summary>
        public event EventHandler Rattacher;

        /// <summary>Mis à true par FSmashRL quand la console est fermée pour de bon.</summary>
        [System.ComponentModel.DesignerSerializationVisibility(System.ComponentModel.DesignerSerializationVisibility.Hidden)]
        public bool FermetureDefinitive { get; set; }

        public FConsole(ConsoleView console)
        {
            InitializeComponent();
            Console = console;
            Text = console.Titre;
            console.Dock = DockStyle.Fill;
            Controls.Add(console);
        }

        private void FConsole_FormClosing(object sender, FormClosingEventArgs e)
        {
            Controls.Remove(Console);
            if (!FermetureDefinitive)
                Rattacher?.Invoke(this, EventArgs.Empty);
        }
    }
}
