namespace SmashRLGui
{
    partial class FScrapeSsbwikiTechniques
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
            this.lblTechnique = new System.Windows.Forms.Label();
            this.txtTechnique = new System.Windows.Forms.TextBox();
            this.lblAll = new System.Windows.Forms.Label();
            this.chkAll = new System.Windows.Forms.CheckBox();
            this.lblApply = new System.Windows.Forms.Label();
            this.chkApply = new System.Windows.Forms.CheckBox();
            this.lblCharactersFile = new System.Windows.Forms.Label();
            this.txtCharactersFile = new System.Windows.Forms.TextBox();
            this.btnParcourirCharactersFile = new System.Windows.Forms.Button();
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
            this.lblDescription.Text = "Scrape Category:Techniques_(SSBU) sur ssbwiki.com. Valide d'abord avec une seule technique (--technique) avant --all.";
            // 
            // lblTechnique
            // 
            this.lblTechnique.Location = new System.Drawing.Point(12, 66);
            this.lblTechnique.Name = "lblTechnique";
            this.lblTechnique.Size = new System.Drawing.Size(200, 20);
            this.lblTechnique.TabIndex = 1;
            this.lblTechnique.Text = "Une technique (--technique)";
            // 
            // txtTechnique
            // 
            this.txtTechnique.Location = new System.Drawing.Point(218, 62);
            this.txtTechnique.Name = "txtTechnique";
            this.txtTechnique.Size = new System.Drawing.Size(330, 23);
            this.txtTechnique.TabIndex = 2;
            this.txtTechnique.Text = "";
            this.txtTechnique.PlaceholderText = "ex : wavedash";
            this.txtTechnique.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblAll
            // 
            this.lblAll.Location = new System.Drawing.Point(12, 98);
            this.lblAll.Name = "lblAll";
            this.lblAll.Size = new System.Drawing.Size(200, 20);
            this.lblAll.TabIndex = 3;
            this.lblAll.Text = "Toutes (--all)";
            // 
            // chkAll
            // 
            this.chkAll.AutoSize = true;
            this.chkAll.Location = new System.Drawing.Point(218, 97);
            this.chkAll.Name = "chkAll";
            this.chkAll.TabIndex = 4;
            this.chkAll.Text = "Scraper toutes les techniques";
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
            // lblCharactersFile
            // 
            this.lblCharactersFile.Location = new System.Drawing.Point(12, 162);
            this.lblCharactersFile.Name = "lblCharactersFile";
            this.lblCharactersFile.Size = new System.Drawing.Size(200, 20);
            this.lblCharactersFile.TabIndex = 7;
            this.lblCharactersFile.Text = "Persos (--characters-file)";
            // 
            // txtCharactersFile
            // 
            this.txtCharactersFile.Location = new System.Drawing.Point(218, 158);
            this.txtCharactersFile.Name = "txtCharactersFile";
            this.txtCharactersFile.Size = new System.Drawing.Size(290, 23);
            this.txtCharactersFile.TabIndex = 8;
            this.txtCharactersFile.Text = "config/characters.yaml";
            this.txtCharactersFile.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirCharactersFile
            // 
            this.btnParcourirCharactersFile.Location = new System.Drawing.Point(514, 157);
            this.btnParcourirCharactersFile.Name = "btnParcourirCharactersFile";
            this.btnParcourirCharactersFile.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirCharactersFile.TabIndex = 9;
            this.btnParcourirCharactersFile.Text = "...";
            this.btnParcourirCharactersFile.UseVisualStyleBackColor = true;
            this.btnParcourirCharactersFile.Click += new System.EventHandler(this.btnParcourirCharactersFile_Click);
            // 
            // lblOut
            // 
            this.lblOut.Location = new System.Drawing.Point(12, 194);
            this.lblOut.Name = "lblOut";
            this.lblOut.Size = new System.Drawing.Size(200, 20);
            this.lblOut.TabIndex = 10;
            this.lblOut.Text = "Sortie (--out)";
            // 
            // txtOut
            // 
            this.txtOut.Location = new System.Drawing.Point(218, 190);
            this.txtOut.Name = "txtOut";
            this.txtOut.Size = new System.Drawing.Size(290, 23);
            this.txtOut.TabIndex = 11;
            this.txtOut.Text = "config/techniques.yaml";
            this.txtOut.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirOut
            // 
            this.btnParcourirOut.Location = new System.Drawing.Point(514, 189);
            this.btnParcourirOut.Name = "btnParcourirOut";
            this.btnParcourirOut.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirOut.TabIndex = 12;
            this.btnParcourirOut.Text = "...";
            this.btnParcourirOut.UseVisualStyleBackColor = true;
            this.btnParcourirOut.Click += new System.EventHandler(this.btnParcourirOut_Click);
            // 
            // lblDelay
            // 
            this.lblDelay.Location = new System.Drawing.Point(12, 226);
            this.lblDelay.Name = "lblDelay";
            this.lblDelay.Size = new System.Drawing.Size(200, 20);
            this.lblDelay.TabIndex = 13;
            this.lblDelay.Text = "Délai entre requêtes (s)";
            // 
            // numDelay
            // 
            this.numDelay.DecimalPlaces = 1;
            this.numDelay.Increment = new decimal(new int[] { 5, 0, 0, 65536 });
            this.numDelay.Location = new System.Drawing.Point(218, 222);
            this.numDelay.Maximum = new decimal(new int[] { 60, 0, 0, 0 });
            this.numDelay.Minimum = new decimal(new int[] { 0, 0, 0, 0 });
            this.numDelay.Name = "numDelay";
            this.numDelay.Size = new System.Drawing.Size(120, 23);
            this.numDelay.TabIndex = 14;
            this.numDelay.Value = new decimal(new int[] { 10, 0, 0, 65536 });
            this.numDelay.ValueChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblApercu
            // 
            this.lblApercu.AutoSize = true;
            this.lblApercu.Location = new System.Drawing.Point(12, 260);
            this.lblApercu.Name = "lblApercu";
            this.lblApercu.TabIndex = 15;
            this.lblApercu.Text = "Commande lancée :";
            // 
            // txtApercu
            // 
            this.txtApercu.Font = new System.Drawing.Font("Consolas", 9F);
            this.txtApercu.Location = new System.Drawing.Point(12, 280);
            this.txtApercu.Multiline = true;
            this.txtApercu.Name = "txtApercu";
            this.txtApercu.ReadOnly = true;
            this.txtApercu.Size = new System.Drawing.Size(536, 44);
            this.txtApercu.TabStop = false;
            this.txtApercu.TabIndex = 16;
            // 
            // btnLancer
            // 
            this.btnLancer.Location = new System.Drawing.Point(340, 334);
            this.btnLancer.Name = "btnLancer";
            this.btnLancer.Size = new System.Drawing.Size(100, 30);
            this.btnLancer.TabIndex = 17;
            this.btnLancer.Text = "Lancer";
            this.btnLancer.UseVisualStyleBackColor = true;
            this.btnLancer.Click += new System.EventHandler(this.btnLancer_Click);
            // 
            // btnAnnuler
            // 
            this.btnAnnuler.DialogResult = System.Windows.Forms.DialogResult.Cancel;
            this.btnAnnuler.Location = new System.Drawing.Point(448, 334);
            this.btnAnnuler.Name = "btnAnnuler";
            this.btnAnnuler.Size = new System.Drawing.Size(100, 30);
            this.btnAnnuler.TabIndex = 18;
            this.btnAnnuler.Text = "Annuler";
            this.btnAnnuler.UseVisualStyleBackColor = true;
            // 
            // FScrapeSsbwikiTechniques
            // 
            this.AcceptButton = this.btnLancer;
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.CancelButton = this.btnAnnuler;
            this.ClientSize = new System.Drawing.Size(560, 376);
            this.Controls.Add(this.lblDescription);
            this.Controls.Add(this.lblTechnique);
            this.Controls.Add(this.txtTechnique);
            this.Controls.Add(this.lblAll);
            this.Controls.Add(this.chkAll);
            this.Controls.Add(this.lblApply);
            this.Controls.Add(this.chkApply);
            this.Controls.Add(this.lblCharactersFile);
            this.Controls.Add(this.txtCharactersFile);
            this.Controls.Add(this.btnParcourirCharactersFile);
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
            this.Name = "FScrapeSsbwikiTechniques";
            this.ShowIcon = false;
            this.ShowInTaskbar = false;
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterParent;
            this.Text = "scrape_ssbwiki_techniques.py : techniques";
            ((System.ComponentModel.ISupportInitialize)(this.numDelay)).EndInit();
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label lblDescription;
        private System.Windows.Forms.Label lblTechnique;
        private System.Windows.Forms.TextBox txtTechnique;
        private System.Windows.Forms.Label lblAll;
        private System.Windows.Forms.CheckBox chkAll;
        private System.Windows.Forms.Label lblApply;
        private System.Windows.Forms.CheckBox chkApply;
        private System.Windows.Forms.Label lblCharactersFile;
        private System.Windows.Forms.TextBox txtCharactersFile;
        private System.Windows.Forms.Button btnParcourirCharactersFile;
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
