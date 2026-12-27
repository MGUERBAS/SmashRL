namespace SmashRLGui
{
    partial class FMainPy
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
            this.lblMode = new System.Windows.Forms.Label();
            this.cboMode = new System.Windows.Forms.ComboBox();
            this.lblConfig = new System.Windows.Forms.Label();
            this.txtConfig = new System.Windows.Forms.TextBox();
            this.btnParcourirConfig = new System.Windows.Forms.Button();
            this.lblStochastic = new System.Windows.Forms.Label();
            this.chkStochastic = new System.Windows.Forms.CheckBox();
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
            this.lblDescription.Text = "Point d'entrée principal. Sans mode, main.py affiche son menu interactif dans la console (tape ton choix dans la zone de saisie en bas de la console).";
            // 
            // lblMode
            // 
            this.lblMode.Location = new System.Drawing.Point(12, 66);
            this.lblMode.Name = "lblMode";
            this.lblMode.Size = new System.Drawing.Size(200, 20);
            this.lblMode.TabIndex = 1;
            this.lblMode.Text = "Mode (--mode)";
            // 
            // cboMode
            // 
            this.cboMode.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
            this.cboMode.Items.AddRange(new object[] { "(menu interactif)", "train : entraînement", "scan : scanner la mémoire", "eval : évaluer le meilleur modèle", "test : diagnostic du projet", "monitor : moniteur live" });
            this.cboMode.Location = new System.Drawing.Point(218, 62);
            this.cboMode.Name = "cboMode";
            this.cboMode.Size = new System.Drawing.Size(330, 23);
            this.cboMode.TabIndex = 2;
            this.cboMode.SelectedIndexChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblConfig
            // 
            this.lblConfig.Location = new System.Drawing.Point(12, 98);
            this.lblConfig.Name = "lblConfig";
            this.lblConfig.Size = new System.Drawing.Size(200, 20);
            this.lblConfig.TabIndex = 3;
            this.lblConfig.Text = "Configuration (--config)";
            // 
            // txtConfig
            // 
            this.txtConfig.Location = new System.Drawing.Point(218, 94);
            this.txtConfig.Name = "txtConfig";
            this.txtConfig.Size = new System.Drawing.Size(290, 23);
            this.txtConfig.TabIndex = 4;
            this.txtConfig.Text = "config/default.yaml";
            this.txtConfig.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirConfig
            // 
            this.btnParcourirConfig.Location = new System.Drawing.Point(514, 93);
            this.btnParcourirConfig.Name = "btnParcourirConfig";
            this.btnParcourirConfig.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirConfig.TabIndex = 5;
            this.btnParcourirConfig.Text = "...";
            this.btnParcourirConfig.UseVisualStyleBackColor = true;
            this.btnParcourirConfig.Click += new System.EventHandler(this.btnParcourirConfig_Click);
            // 
            // lblStochastic
            // 
            this.lblStochastic.Location = new System.Drawing.Point(12, 130);
            this.lblStochastic.Name = "lblStochastic";
            this.lblStochastic.Size = new System.Drawing.Size(200, 20);
            this.lblStochastic.TabIndex = 6;
            this.lblStochastic.Text = "Eval stochastique (--stochastic)";
            // 
            // chkStochastic
            // 
            this.chkStochastic.AutoSize = true;
            this.chkStochastic.Location = new System.Drawing.Point(218, 129);
            this.chkStochastic.Name = "chkStochastic";
            this.chkStochastic.TabIndex = 7;
            this.chkStochastic.Text = "Échantillonner les actions (style varié, mode eval)";
            this.chkStochastic.UseVisualStyleBackColor = true;
            this.chkStochastic.CheckedChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblApercu
            // 
            this.lblApercu.AutoSize = true;
            this.lblApercu.Location = new System.Drawing.Point(12, 164);
            this.lblApercu.Name = "lblApercu";
            this.lblApercu.TabIndex = 8;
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
            this.txtApercu.TabIndex = 9;
            // 
            // btnLancer
            // 
            this.btnLancer.Location = new System.Drawing.Point(340, 238);
            this.btnLancer.Name = "btnLancer";
            this.btnLancer.Size = new System.Drawing.Size(100, 30);
            this.btnLancer.TabIndex = 10;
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
            this.btnAnnuler.TabIndex = 11;
            this.btnAnnuler.Text = "Annuler";
            this.btnAnnuler.UseVisualStyleBackColor = true;
            // 
            // FMainPy
            // 
            this.AcceptButton = this.btnLancer;
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.CancelButton = this.btnAnnuler;
            this.ClientSize = new System.Drawing.Size(560, 280);
            this.Controls.Add(this.lblDescription);
            this.Controls.Add(this.lblMode);
            this.Controls.Add(this.cboMode);
            this.Controls.Add(this.lblConfig);
            this.Controls.Add(this.txtConfig);
            this.Controls.Add(this.btnParcourirConfig);
            this.Controls.Add(this.lblStochastic);
            this.Controls.Add(this.chkStochastic);
            this.Controls.Add(this.lblApercu);
            this.Controls.Add(this.txtApercu);
            this.Controls.Add(this.btnLancer);
            this.Controls.Add(this.btnAnnuler);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.Name = "FMainPy";
            this.ShowIcon = false;
            this.ShowInTaskbar = false;
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterParent;
            this.Text = "main.py : menu principal SmashRL";

            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label lblDescription;
        private System.Windows.Forms.Label lblMode;
        private System.Windows.Forms.ComboBox cboMode;
        private System.Windows.Forms.Label lblConfig;
        private System.Windows.Forms.TextBox txtConfig;
        private System.Windows.Forms.Button btnParcourirConfig;
        private System.Windows.Forms.Label lblStochastic;
        private System.Windows.Forms.CheckBox chkStochastic;
        private System.Windows.Forms.Label lblApercu;
        private System.Windows.Forms.TextBox txtApercu;
        private System.Windows.Forms.Button btnLancer;
        private System.Windows.Forms.Button btnAnnuler;
    }
}
