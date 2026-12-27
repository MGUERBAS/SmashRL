using System;
using System.Text;
using System.Windows.Forms;

namespace SmashRLGui
{
    internal static class Program
    {
        [STAThread]
        private static void Main()
        {
            // Rend disponibles les pages de code OEM (850...) pour lire la sortie de cmd.exe.
            Encoding.RegisterProvider(CodePagesEncodingProvider.Instance);
            ApplicationConfiguration.Initialize();
            Application.Run(new FSmashRL());
        }
    }
}
