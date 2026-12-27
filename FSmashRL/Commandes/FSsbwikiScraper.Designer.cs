namespace SmashRLGui
{
    partial class FSsbwikiScraper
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
            this.lblChar = new System.Windows.Forms.Label();
            this.txtChar = new System.Windows.Forms.TextBox();
            this.lblAll = new System.Windows.Forms.Label();
            this.chkAll = new System.Windows.Forms.CheckBox();
            this.lblApply = new System.Windows.Forms.Label();
            this.chkApply = new System.Windows.Forms.CheckBox();
            this.lblOut = new System.Windows.Forms.Label();
            this.txtOut = new System.Windows.Forms.TextBox();
            this.btnParcourirOut = new System.Windows.Forms.Button();
            this.lblDelay = new System.Windows.Forms.Label();
            this.numDelay = new System.Windows.Forms.NumericUpDown();
            this.lblApercu = new System.Windows.Forms.Label();
            this.txtApercu = new System.Windows.Forms.TextBox();
            this.btnLancer = new System.Windows.Forms.Button();
            this.btnAnnuler = new System.Windows.Forms.Button();
            ((System.ComponentModel.ISupportInitialize)(this.numDelay)).BeginInit();
            this.SuspendLayout();
            // 
            // lblDescription
            // 
            this.lblDescription.Location = new System.Drawing.Point(12, 12);
            this.lblDescription.Name = "lblDescription";
            this.lblDescription.Size = new System.Drawing.Size(536, 40);
            this.lblDescription.TabIndex = 0;
            this.lblDescription.Text = "Scrape ssbwiki.com pour ajouter des notes stratégiques courtes par coup. Valide d'abord avec un seul perso (--char) avant --all.";
            // 
            // lblChar
            // 
            this.lblChar.Location = new System.Drawing.Point(12, 66);
            this.lblChar.Name = "lblChar";
            this.lblChar.Size = new System.Drawing.Size(200, 20);
            this.lblChar.TabIndex = 1;
            this.lblChar.Text = "Un perso (--char)";
            // 
            // txtChar
            // 
            this.txtChar.Location = new System.Drawing.Point(218, 62);
            this.txtChar.Name = "txtChar";
            this.txtChar.Size = new System.Drawing.Size(330, 23);
            this.txtChar.TabIndex = 2;
            this.txtChar.Text = "";
            this.txtChar.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblAll
            // 
            this.lblAll.Location = new System.Drawing.Point(12, 98);
            this.lblAll.Name = "lblAll";
            this.lblAll.Size = new System.Drawing.Size(200, 20);
            this.lblAll.TabIndex = 3;
            this.lblAll.Text = "Tout le roster (--all)";
            // 
            // chkAll
            // 
            this.chkAll.AutoSize = true;
            this.chkAll.Location = new System.Drawing.Point(218, 97);
            this.chkAll.Name = "chkAll";
            this.chkAll.TabIndex = 4;
            this.chkAll.Text = "Scraper tout le roster";
            this.chkAll.UseVisualStyleBackColor = true;
            this.chkAll.CheckedChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblApply
            // 
            this.lblApply.Location = new System.Drawing.Point(12, 130);
            this.lblApply.Name = "lblApply";
            this.lblApply.Size = new System.Drawing.Size(200, 20);
            this.lblApply.TabIndex = 5;
            this.lblApply.Text = "Écrire (--apply)";
            // 
            // chkApply
            // 
            this.chkApply.AutoSize = true;
            this.chkApply.Location = new System.Drawing.Point(218, 129);
            this.chkApply.Name = "chkApply";
            this.chkApply.TabIndex = 6;
            this.chkApply.Text = "Écrire réellement les changements";
            this.chkApply.UseVisualStyleBackColor = true;
            this.chkApply.CheckedChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblOut
            // 
            this.lblOut.Location = new System.Drawing.Point(12, 162);
            this.lblOut.Name = "lblOut";
            this.lblOut.Size = new System.Drawing.Size(200, 20);
            this.lblOut.TabIndex = 7;
            this.lblOut.Text = "Sortie (--out)";
            // 
            // txtOut
            // 
            this.txtOut.Location = new System.Drawing.Point(218, 158);
            this.txtOut.Name = "txtOut";
            this.txtOut.Size = new System.Drawing.Size(290, 23);
            this.txtOut.TabIndex = 8;
            this.txtOut.Text = "config/characters.yaml";
            this.txtOut.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirOut
            // 
            this.btnParcourirOut.Location = new System.Drawing.Point(514, 157);
            this.btnParcourirOut.Name = "btnParcourirOut";
            this.btnParcourirOut.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirOut.TabIndex = 9;
            this.btnParcourirOut.Text = "...";
            this.btnParcourirOut.UseVisualStyleBackColor = true;
            this.btnParcourirOut.Click += new System.EventHandler(this.btnParcourirOut_Click);
            // 
            // lblDelay
            // 
            this.lblDelay.Location = new System.Drawing.Point(12, 194);
            this.lblDelay.Name = "lblDelay";
            this.lblDelay.Size = new System.Drawing.Size(200, 20);
            this.lblDelay.TabIndex = 10;
            this.lblDelay.Text = "Délai entre requêtes (s)";
            // 
            // numDelay
            // 
            this.numDelay.DecimalPlaces = 1;
            this.numDelay.Increment = new decimal(new int[] { 5, 0, 0, 65536 });
            this.numDelay.Location = new System.Drawing.Point(218, 190);
            this.numDelay.Maximum = new decimal(new int[] { 60, 0, 0, 0 });
            this.numDelay.Minimum = new decimal(new int[] { 0, 0, 0, 0 });
            this.numDelay.Name = "numDelay";
            this.numDelay.Size = new System.Drawing.Size(120, 23);
            this.numDelay.TabIndex = 11;
            this.numDelay.Value = new decimal(new int[] { 10, 0, 0, 65536 });
            this.numDelay.ValueChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblApercu
            // 
            this.lblApercu.AutoSize = true;
            this.lblApercu.Location = new System.Drawing.Point(12, 228);
            this.lblApercu.Name = "lblApercu";
            this.lblApercu.TabIndex = 12;
            this.lblApercu.Text = "Commande lancée :";
            // 
            // txtApercu
            // 
            this.txtApercu.Font = new System.Drawing.Font("Consolas", 9F);
            this.txtApercu.Location = new System.Drawing.Point(12, 248);
            this.txtApercu.Multiline = true;
            this.txtApercu.Name = "txtApercu";
            this.txtApercu.ReadOnly = true;
            this.txtApercu.Size = new System.Drawing.Size(536, 44);
            this.txtApercu.TabStop = false;
            this.txtApercu.TabIndex = 13;
            // 
            // btnLancer
            // 
            this.btnLancer.Location = new System.Drawing.Point(340, 302);
            this.btnLancer.Name = "btnLancer";
            this.btnLancer.Size = new System.Drawing.Size(100, 30);
            this.btnLancer.TabIndex = 14;
            this.btnLancer.Text = "Lancer";
            this.btnLancer.UseVisualStyleBackColor = true;
            this.btnLancer.Click += new System.EventHandler(this.btnLancer_Click);
            // 
            // btnAnnuler
            // 
            this.btnAnnuler.DialogResult = System.Windows.Forms.DialogResult.Cancel;
            this.btnAnnuler.Location = new System.Drawing.Point(448, 302);
            this.btnAnnuler.Name = "btnAnnuler";
            this.btnAnnuler.Size = new System.Drawing.Size(100, 30);
            this.btnAnnuler.TabIndex = 15;
            this.btnAnnuler.Text = "Annuler";
            this.btnAnnuler.UseVisualStyleBackColor = true;
            // 
            // FSsbwikiScraper
            // 
            this.AcceptButton = this.btnLancer;
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.CancelButton = this.btnAnnuler;
            this.ClientSize = new System.Drawing.Size(560, 344);
            this.Controls.Add(this.lblDescription);
            this.Controls.Add(this.lblChar);
            this.Controls.Add(this.txtChar);
            this.Controls.Add(this.lblAll);
            this.Controls.Add(this.chkAll);
            this.Controls.Add(this.lblApply);
            this.Controls.Add(this.chkApply);
            this.Controls.Add(this.lblOut);
            this.Controls.Add(this.txtOut);
            this.Controls.Add(this.btnParcourirOut);
            this.Controls.Add(this.lblDelay);
            this.Controls.Add(this.numDelay);
            this.Controls.Add(this.lblApercu);
            this.Controls.Add(this.txtApercu);
            this.Controls.Add(this.btnLancer);
            this.Controls.Add(this.btnAnnuler);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.Name = "FSsbwikiScraper";
            this.ShowIcon = false;
            this.ShowInTaskbar = false;
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterParent;
            this.Text = "ssbwiki_scraper.py : notes stratégiques";
            ((System.ComponentModel.ISupportInitialize)(this.numDelay)).EndInit();
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label lblDescription;
        private System.Windows.Forms.Label lblChar;
        private System.Windows.Forms.TextBox txtChar;
        private System.Windows.Forms.Label lblAll;
        private System.Windows.Forms.CheckBox chkAll;
        private System.Windows.Forms.Label lblApply;
        private System.Windows.Forms.CheckBox chkApply;
        private System.Windows.Forms.Label lblOut;
        private System.Windows.Forms.TextBox txtOut;
        private System.Windows.Forms.Button btnParcourirOut;
        private System.Windows.Forms.Label lblDelay;
        private System.Windows.Forms.NumericUpDown numDelay;
        private System.Windows.Forms.Label lblApercu;
        private System.Windows.Forms.TextBox txtApercu;
        private System.Windows.Forms.Button btnLancer;
        private System.Windows.Forms.Button btnAnnuler;
    }
}
