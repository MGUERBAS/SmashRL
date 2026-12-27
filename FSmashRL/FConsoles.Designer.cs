namespace SmashRLGui
{
    partial class FConsoles
    {
        private System.ComponentModel.IContainer components = null;

        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null))
            {
                components.Dispose();
            }
            base.Dispose(disposing);
        }

        #region Code généré par le Concepteur Windows Form

        private void InitializeComponent()
        {
            this.tabConsoles = new System.Windows.Forms.TabControl();
            this.SuspendLayout();
            // 
            // tabConsoles
            // 
            this.tabConsoles.Dock = System.Windows.Forms.DockStyle.Fill;
            this.tabConsoles.Location = new System.Drawing.Point(0, 0);
            this.tabConsoles.Name = "tabConsoles";
            this.tabConsoles.SelectedIndex = 0;
            this.tabConsoles.Size = new System.Drawing.Size(1000, 550);
            this.tabConsoles.TabIndex = 0;
            // 
            // FConsoles
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.ClientSize = new System.Drawing.Size(1000, 550);
            this.Controls.Add(this.tabConsoles);
            this.Name = "FConsoles";
            this.ShowIcon = false;
            this.StartPosition = System.Windows.Forms.FormStartPosition.Manual;
            this.Text = "Consoles SmashRL";
            this.FormClosing += new System.Windows.Forms.FormClosingEventHandler(this.FConsoles_FormClosing);
            this.ResumeLayout(false);

        }

        #endregion

        private System.Windows.Forms.TabControl tabConsoles;
    }
}
