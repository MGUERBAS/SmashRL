namespace SmashRLGui
{
    partial class FParametres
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
            this.lblDossier = new System.Windows.Forms.Label();
            this.txtDossier = new System.Windows.Forms.TextBox();
            this.btnParcourirDossier = new System.Windows.Forms.Button();
            this.btnDetecter = new System.Windows.Forms.Button();
            this.lblPython = new System.Windows.Forms.Label();
            this.txtPython = new System.Windows.Forms.TextBox();
            this.lblPythonArgs = new System.Windows.Forms.Label();
            this.txtPythonArgs = new System.Windows.Forms.TextBox();
            this.btnOk = new System.Windows.Forms.Button();
            this.btnAnnuler = new System.Windows.Forms.Button();
            this.SuspendLayout();
            // 
            // lblDossier
            // 
            this.lblDossier.Location = new System.Drawing.Point(12, 16);
            this.lblDossier.Name = "lblDossier";
            this.lblDossier.Size = new System.Drawing.Size(150, 20);
            this.lblDossier.TabIndex = 0;
            this.lblDossier.Text = "Dossier SmashRL";
            // 
            // txtDossier
            // 
            this.txtDossier.Location = new System.Drawing.Point(168, 12);
            this.txtDossier.Name = "txtDossier";
            this.txtDossier.Size = new System.Drawing.Size(300, 23);
            this.txtDossier.TabIndex = 1;
            // 
            // btnParcourirDossier
            // 
            this.btnParcourirDossier.Location = new System.Drawing.Point(474, 11);
            this.btnParcourirDossier.Name = "btnParcourirDossier";
            this.btnParcourirDossier.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirDossier.TabIndex = 2;
            this.btnParcourirDossier.Text = "...";
            this.btnParcourirDossier.UseVisualStyleBackColor = true;
            this.btnParcourirDossier.Click += new System.EventHandler(this.btnParcourirDossier_Click);
            // 
            // btnDetecter
            // 
            this.btnDetecter.Location = new System.Drawing.Point(514, 11);
            this.btnDetecter.Name = "btnDetecter";
            this.btnDetecter.Size = new System.Drawing.Size(74, 25);
            this.btnDetecter.TabIndex = 3;
            this.btnDetecter.Text = "Détecter";
            this.btnDetecter.UseVisualStyleBackColor = true;
            this.btnDetecter.Click += new System.EventHandler(this.btnDetecter_Click);
            // 
            // lblPython
            // 
            this.lblPython.Location = new System.Drawing.Point(12, 50);
            this.lblPython.Name = "lblPython";
            this.lblPython.Size = new System.Drawing.Size(150, 20);
            this.lblPython.TabIndex = 4;
            this.lblPython.Text = "Commande Python";
            // 
            // txtPython
            // 
            this.txtPython.Location = new System.Drawing.Point(168, 46);
            this.txtPython.Name = "txtPython";
            this.txtPython.Size = new System.Drawing.Size(300, 23);
            this.txtPython.TabIndex = 5;
            // 
            // lblPythonArgs
            // 
            this.lblPythonArgs.Location = new System.Drawing.Point(12, 84);
            this.lblPythonArgs.Name = "lblPythonArgs";
            this.lblPythonArgs.Size = new System.Drawing.Size(150, 20);
            this.lblPythonArgs.TabIndex = 6;
            this.lblPythonArgs.Text = "Arguments Python";
            // 
            // txtPythonArgs
            // 
            this.txtPythonArgs.Location = new System.Drawing.Point(168, 80);
            this.txtPythonArgs.Name = "txtPythonArgs";
            this.txtPythonArgs.PlaceholderText = "ex : -3.13";
            this.txtPythonArgs.Size = new System.Drawing.Size(300, 23);
            this.txtPythonArgs.TabIndex = 7;
            // 
            // btnOk
            // 
            this.btnOk.Location = new System.Drawing.Point(382, 120);
            this.btnOk.Name = "btnOk";
            this.btnOk.Size = new System.Drawing.Size(100, 30);
            this.btnOk.TabIndex = 8;
            this.btnOk.Text = "OK";
            this.btnOk.UseVisualStyleBackColor = true;
            this.btnOk.Click += new System.EventHandler(this.btnOk_Click);
            // 
            // btnAnnuler
            // 
            this.btnAnnuler.DialogResult = System.Windows.Forms.DialogResult.Cancel;
            this.btnAnnuler.Location = new System.Drawing.Point(488, 120);
            this.btnAnnuler.Name = "btnAnnuler";
            this.btnAnnuler.Size = new System.Drawing.Size(100, 30);
            this.btnAnnuler.TabIndex = 9;
            this.btnAnnuler.Text = "Annuler";
            this.btnAnnuler.UseVisualStyleBackColor = true;
            // 
            // FParametres
            // 
            this.AcceptButton = this.btnOk;
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.CancelButton = this.btnAnnuler;
            this.ClientSize = new System.Drawing.Size(600, 162);
            this.Controls.Add(this.lblDossier);
            this.Controls.Add(this.txtDossier);
            this.Controls.Add(this.btnParcourirDossier);
            this.Controls.Add(this.btnDetecter);
            this.Controls.Add(this.lblPython);
            this.Controls.Add(this.txtPython);
            this.Controls.Add(this.lblPythonArgs);
            this.Controls.Add(this.txtPythonArgs);
            this.Controls.Add(this.btnOk);
            this.Controls.Add(this.btnAnnuler);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.Name = "FParametres";
            this.ShowIcon = false;
            this.ShowInTaskbar = false;
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterParent;
            this.Text = "Paramètres";
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label lblDossier;
        private System.Windows.Forms.TextBox txtDossier;
        private System.Windows.Forms.Button btnParcourirDossier;
        private System.Windows.Forms.Button btnDetecter;
        private System.Windows.Forms.Label lblPython;
        private System.Windows.Forms.TextBox txtPython;
        private System.Windows.Forms.Label lblPythonArgs;
        private System.Windows.Forms.TextBox txtPythonArgs;
        private System.Windows.Forms.Button btnOk;
        private System.Windows.Forms.Button btnAnnuler;
    }
}
