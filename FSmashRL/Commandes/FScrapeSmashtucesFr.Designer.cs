namespace SmashRLGui
{
    partial class FScrapeSmashtucesFr
    {
        /// <summary>
        /// Variable nécessaire au concepteur.
        /// </summary>
        private System.ComponentModel.IContainer components = null;

        /// <summary>
        /// Nettoyage des ressources utilisées.
        /// </summary>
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
            this.lblDescription = new System.Windows.Forms.Label();
            this.lblFile = new System.Windows.Forms.Label();
            this.txtFile = new System.Windows.Forms.TextBox();
            this.btnParcourirFile = new System.Windows.Forms.Button();
            this.lblOut = new System.Windows.Forms.Label();
            this.txtOut = new System.Windows.Forms.TextBox();
            this.btnParcourirOut = new System.Windows.Forms.Button();
            this.lblApply = new System.Windows.Forms.Label();
            this.chkApply = new System.Windows.Forms.CheckBox();
            this.lblApercu = new System.Windows.Forms.Label();
            this.txtApercu = new System.Windows.Forms.TextBox();
            this.btnLancer = new System.Windows.Forms.Button();
            this.btnAnnuler = new System.Windows.Forms.Button();

            this.SuspendLayout();
            // 
            // lblDescription
            // 
            this.lblDescription.Location = new System.Drawing.Point(12, 12);
            this.lblDescription.Name = "lblDescription";
            this.lblDescription.Size = new System.Drawing.Size(536, 40);
            this.lblDescription.TabIndex = 0;
            this.lblDescription.Text = "Scrape la section Techniques de Smashtuces (Ultimate) FR. Si le site renvoie 403 (Cloudflare), donne la page HTML sauvegardée avec Ctrl+S.";
            // 
            // lblFile
            // 
            this.lblFile.Location = new System.Drawing.Point(12, 66);
            this.lblFile.Name = "lblFile";
            this.lblFile.Size = new System.Drawing.Size(200, 20);
            this.lblFile.TabIndex = 1;
            this.lblFile.Text = "Page HTML locale (--file)";
            // 
            // txtFile
            // 
            this.txtFile.Location = new System.Drawing.Point(218, 62);
            this.txtFile.Name = "txtFile";
            this.txtFile.Size = new System.Drawing.Size(290, 23);
            this.txtFile.TabIndex = 2;
            this.txtFile.Text = "";
            this.txtFile.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirFile
            // 
            this.btnParcourirFile.Location = new System.Drawing.Point(514, 61);
            this.btnParcourirFile.Name = "btnParcourirFile";
            this.btnParcourirFile.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirFile.TabIndex = 3;
            this.btnParcourirFile.Text = "...";
            this.btnParcourirFile.UseVisualStyleBackColor = true;
            this.btnParcourirFile.Click += new System.EventHandler(this.btnParcourirFile_Click);
            // 
            // lblOut
            // 
            this.lblOut.Location = new System.Drawing.Point(12, 98);
            this.lblOut.Name = "lblOut";
            this.lblOut.Size = new System.Drawing.Size(200, 20);
            this.lblOut.TabIndex = 4;
            this.lblOut.Text = "Sortie (--out)";
            // 
            // txtOut
            // 
            this.txtOut.Location = new System.Drawing.Point(218, 94);
            this.txtOut.Name = "txtOut";
            this.txtOut.Size = new System.Drawing.Size(290, 23);
            this.txtOut.TabIndex = 5;
            this.txtOut.Text = "config/smashtuces_techniques.yaml";
            this.txtOut.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirOut
            // 
            this.btnParcourirOut.Location = new System.Drawing.Point(514, 93);
            this.btnParcourirOut.Name = "btnParcourirOut";
            this.btnParcourirOut.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirOut.TabIndex = 6;
            this.btnParcourirOut.Text = "...";
            this.btnParcourirOut.UseVisualStyleBackColor = true;
            this.btnParcourirOut.Click += new System.EventHandler(this.btnParcourirOut_Click);
            // 
            // lblApply
            // 
            this.lblApply.Location = new System.Drawing.Point(12, 130);
            this.lblApply.Name = "lblApply";
            this.lblApply.Size = new System.Drawing.Size(200, 20);
            this.lblApply.TabIndex = 7;
            this.lblApply.Text = "Écrire (--apply)";
            // 
            // chkApply
            // 
            this.chkApply.AutoSize = true;
            this.chkApply.Location = new System.Drawing.Point(218, 129);
            this.chkApply.Name = "chkApply";
            this.chkApply.TabIndex = 8;
            this.chkApply.Text = "Écrire réellement les changements";
            this.chkApply.UseVisualStyleBackColor = true;
            this.chkApply.CheckedChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblApercu
            // 
            this.lblApercu.AutoSize = true;
            this.lblApercu.Location = new System.Drawing.Point(12, 164);
            this.lblApercu.Name = "lblApercu";
            this.lblApercu.TabIndex = 9;
            this.lblApercu.Text = "Commande lancée :";
            // 
            // txtApercu
            // 
            this.txtApercu.Font = new System.Drawing.Font("Consolas", 9F);
            this.txtApercu.Location = new System.Drawing.Point(12, 184);
            this.txtApercu.Multiline = true;
            this.txtApercu.Name = "txtApercu";
            this.txtApercu.ReadOnly = true;
            this.txtApercu.Size = new System.Drawing.Size(536, 44);
            this.txtApercu.TabStop = false;
            this.txtApercu.TabIndex = 10;
            // 
            // btnLancer
            // 
            this.btnLancer.Location = new System.Drawing.Point(340, 238);
            this.btnLancer.Name = "btnLancer";
            this.btnLancer.Size = new System.Drawing.Size(100, 30);
            this.btnLancer.TabIndex = 11;
            this.btnLancer.Text = "Lancer";
            this.btnLancer.UseVisualStyleBackColor = true;
            this.btnLancer.Click += new System.EventHandler(this.btnLancer_Click);
            // 
            // btnAnnuler
            // 
            this.btnAnnuler.DialogResult = System.Windows.Forms.DialogResult.Cancel;
            this.btnAnnuler.Location = new System.Drawing.Point(448, 238);
            this.btnAnnuler.Name = "btnAnnuler";
            this.btnAnnuler.Size = new System.Drawing.Size(100, 30);
            this.btnAnnuler.TabIndex = 12;
            this.btnAnnuler.Text = "Annuler";
            this.btnAnnuler.UseVisualStyleBackColor = true;
            // 
            // FScrapeSmashtucesFr
            // 
            this.AcceptButton = this.btnLancer;
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.CancelButton = this.btnAnnuler;
            this.ClientSize = new System.Drawing.Size(560, 280);
            this.Controls.Add(this.lblDescription);
            this.Controls.Add(this.lblFile);
            this.Controls.Add(this.txtFile);
            this.Controls.Add(this.btnParcourirFile);
            this.Controls.Add(this.lblOut);
            this.Controls.Add(this.txtOut);
            this.Controls.Add(this.btnParcourirOut);
            this.Controls.Add(this.lblApply);
            this.Controls.Add(this.chkApply);
            this.Controls.Add(this.lblApercu);
            this.Controls.Add(this.txtApercu);
            this.Controls.Add(this.btnLancer);
            this.Controls.Add(this.btnAnnuler);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.Name = "FScrapeSmashtucesFr";
            this.ShowIcon = false;
            this.ShowInTaskbar = false;
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterParent;
            this.Text = "scrape_smashtuces_fr.py : Smashtuces FR";

            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label lblDescription;
        private System.Windows.Forms.Label lblFile;
        private System.Windows.Forms.TextBox txtFile;
        private System.Windows.Forms.Button btnParcourirFile;
        private System.Windows.Forms.Label lblOut;
        private System.Windows.Forms.TextBox txtOut;
        private System.Windows.Forms.Button btnParcourirOut;
        private System.Windows.Forms.Label lblApply;
        private System.Windows.Forms.CheckBox chkApply;
        private System.Windows.Forms.Label lblApercu;
        private System.Windows.Forms.TextBox txtApercu;
        private System.Windows.Forms.Button btnLancer;
        private System.Windows.Forms.Button btnAnnuler;
    }
}
