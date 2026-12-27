namespace SmashRLGui
{
    partial class FRecordHumanPlay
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
            this.lblConfig = new System.Windows.Forms.Label();
            this.txtConfig = new System.Windows.Forms.TextBox();
            this.btnParcourirConfig = new System.Windows.Forms.Button();
            this.lblOut = new System.Windows.Forms.Label();
            this.txtOut = new System.Windows.Forms.TextBox();
            this.btnParcourirOut = new System.Windows.Forms.Button();
            this.lblFlushEvery = new System.Windows.Forms.Label();
            this.numFlushEvery = new System.Windows.Forms.NumericUpDown();
            this.chkTapJump = new System.Windows.Forms.CheckBox();
            this.lblApercu = new System.Windows.Forms.Label();
            this.txtApercu = new System.Windows.Forms.TextBox();
            this.btnLancer = new System.Windows.Forms.Button();
            this.btnAnnuler = new System.Windows.Forms.Button();
            ((System.ComponentModel.ISupportInitialize)(this.numFlushEvery)).BeginInit();
            this.SuspendLayout();
            // 
            // lblDescription
            // 
            this.lblDescription.Location = new System.Drawing.Point(12, 12);
            this.lblDescription.Name = "lblDescription";
            this.lblDescription.Size = new System.Drawing.Size(536, 40);
            this.lblDescription.TabIndex = 0;
            this.lblDescription.Text = "Enregistre tes parties pour l'imitation. F9 démarre/met en pause l'enregistrement, F10 arrête (touches captées globalement, la fenêtre peut rester en arrière-plan).";
            // 
            // lblConfig
            // 
            this.lblConfig.Location = new System.Drawing.Point(12, 66);
            this.lblConfig.Name = "lblConfig";
            this.lblConfig.Size = new System.Drawing.Size(200, 20);
            this.lblConfig.TabIndex = 1;
            this.lblConfig.Text = "Configuration (--config)";
            // 
            // txtConfig
            // 
            this.txtConfig.Location = new System.Drawing.Point(218, 62);
            this.txtConfig.Name = "txtConfig";
            this.txtConfig.Size = new System.Drawing.Size(290, 23);
            this.txtConfig.TabIndex = 2;
            this.txtConfig.Text = "config/default.yaml";
            this.txtConfig.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirConfig
            // 
            this.btnParcourirConfig.Location = new System.Drawing.Point(514, 61);
            this.btnParcourirConfig.Name = "btnParcourirConfig";
            this.btnParcourirConfig.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirConfig.TabIndex = 3;
            this.btnParcourirConfig.Text = "...";
            this.btnParcourirConfig.UseVisualStyleBackColor = true;
            this.btnParcourirConfig.Click += new System.EventHandler(this.btnParcourirConfig_Click);
            // 
            // lblOut
            // 
            this.lblOut.Location = new System.Drawing.Point(12, 98);
            this.lblOut.Name = "lblOut";
            this.lblOut.Size = new System.Drawing.Size(200, 20);
            this.lblOut.TabIndex = 4;
            this.lblOut.Text = "Fichier de sortie (--out)";
            // 
            // txtOut
            // 
            this.txtOut.Location = new System.Drawing.Point(218, 94);
            this.txtOut.Name = "txtOut";
            this.txtOut.Size = new System.Drawing.Size(290, 23);
            this.txtOut.TabIndex = 5;
            this.txtOut.Text = "data/human/partie";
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
            // lblFlushEvery
            // 
            this.lblFlushEvery.Location = new System.Drawing.Point(12, 130);
            this.lblFlushEvery.Name = "lblFlushEvery";
            this.lblFlushEvery.Size = new System.Drawing.Size(200, 20);
            this.lblFlushEvery.TabIndex = 7;
            this.lblFlushEvery.Text = "Sauvegarde tous les N frames";
            // 
            // numFlushEvery
            // 
            this.numFlushEvery.Location = new System.Drawing.Point(218, 126);
            this.numFlushEvery.Maximum = new decimal(new int[] { 10000000, 0, 0, 0 });
            this.numFlushEvery.Minimum = new decimal(new int[] { 60, 0, 0, 0 });
            this.numFlushEvery.Name = "numFlushEvery";
            this.numFlushEvery.Size = new System.Drawing.Size(120, 23);
            this.numFlushEvery.TabIndex = 8;
            this.numFlushEvery.Value = new decimal(new int[] { 18000, 0, 0, 0 });
            this.numFlushEvery.ValueChanged += new System.EventHandler(this.Option_Changed);
            // 
            // chkTapJump
            // 
            this.chkTapJump.AutoSize = true;
            this.chkTapJump.Location = new System.Drawing.Point(12, 160);
            this.chkTapJump.Name = "chkTapJump";
            this.chkTapJump.TabIndex = 20;
            this.chkTapJump.Text = "Mon profil a le saut au stick activé : haut sans bouton = JUMP (--tap-jump)";
            this.chkTapJump.CheckedChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblApercu
            // 
            this.lblApercu.AutoSize = true;
            this.lblApercu.Location = new System.Drawing.Point(12, 196);
            this.lblApercu.Name = "lblApercu";
            this.lblApercu.TabIndex = 9;
            this.lblApercu.Text = "Commande lancée :";
            // 
            // txtApercu
            // 
            this.txtApercu.Font = new System.Drawing.Font("Consolas", 9F);
            this.txtApercu.Location = new System.Drawing.Point(12, 216);
            this.txtApercu.Multiline = true;
            this.txtApercu.Name = "txtApercu";
            this.txtApercu.ReadOnly = true;
            this.txtApercu.Size = new System.Drawing.Size(536, 44);
            this.txtApercu.TabStop = false;
            this.txtApercu.TabIndex = 10;
            // 
            // btnLancer
            // 
            this.btnLancer.Location = new System.Drawing.Point(340, 270);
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
            this.btnAnnuler.Location = new System.Drawing.Point(448, 270);
            this.btnAnnuler.Name = "btnAnnuler";
            this.btnAnnuler.Size = new System.Drawing.Size(100, 30);
            this.btnAnnuler.TabIndex = 12;
            this.btnAnnuler.Text = "Annuler";
            this.btnAnnuler.UseVisualStyleBackColor = true;
            // 
            // FRecordHumanPlay
            // 
            this.AcceptButton = this.btnLancer;
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.CancelButton = this.btnAnnuler;
            this.ClientSize = new System.Drawing.Size(560, 312);
            this.Controls.Add(this.lblDescription);
            this.Controls.Add(this.lblConfig);
            this.Controls.Add(this.txtConfig);
            this.Controls.Add(this.btnParcourirConfig);
            this.Controls.Add(this.lblOut);
            this.Controls.Add(this.txtOut);
            this.Controls.Add(this.btnParcourirOut);
            this.Controls.Add(this.lblFlushEvery);
            this.Controls.Add(this.numFlushEvery);
            this.Controls.Add(this.chkTapJump);
            this.Controls.Add(this.lblApercu);
            this.Controls.Add(this.txtApercu);
            this.Controls.Add(this.btnLancer);
            this.Controls.Add(this.btnAnnuler);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.Name = "FRecordHumanPlay";
            this.ShowIcon = false;
            this.ShowInTaskbar = false;
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterParent;
            this.Text = "record_human_play.py : enregistrer tes parties";
            ((System.ComponentModel.ISupportInitialize)(this.numFlushEvery)).EndInit();
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label lblDescription;
        private System.Windows.Forms.Label lblConfig;
        private System.Windows.Forms.TextBox txtConfig;
        private System.Windows.Forms.Button btnParcourirConfig;
        private System.Windows.Forms.Label lblOut;
        private System.Windows.Forms.TextBox txtOut;
        private System.Windows.Forms.Button btnParcourirOut;
        private System.Windows.Forms.Label lblFlushEvery;
        private System.Windows.Forms.NumericUpDown numFlushEvery;
        private System.Windows.Forms.CheckBox chkTapJump;
        private System.Windows.Forms.Label lblApercu;
        private System.Windows.Forms.TextBox txtApercu;
        private System.Windows.Forms.Button btnLancer;
        private System.Windows.Forms.Button btnAnnuler;
    }
}
