namespace SmashRLGui
{
    partial class FTrainImitation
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
            this.lblData = new System.Windows.Forms.Label();
            this.txtData = new System.Windows.Forms.TextBox();
            this.btnParcourirData = new System.Windows.Forms.Button();
            this.lblConfig = new System.Windows.Forms.Label();
            this.txtConfig = new System.Windows.Forms.TextBox();
            this.btnParcourirConfig = new System.Windows.Forms.Button();
            this.lblEpochs = new System.Windows.Forms.Label();
            this.numEpochs = new System.Windows.Forms.NumericUpDown();
            this.lblLr = new System.Windows.Forms.Label();
            this.numLr = new System.Windows.Forms.NumericUpDown();
            this.lblValFraction = new System.Windows.Forms.Label();
            this.numValFraction = new System.Windows.Forms.NumericUpDown();
            this.lblButtonLossWeight = new System.Windows.Forms.Label();
            this.numButtonLossWeight = new System.Windows.Forms.NumericUpDown();
            this.lblStickLossWeight = new System.Windows.Forms.Label();
            this.numStickLossWeight = new System.Windows.Forms.NumericUpDown();
            this.lblSaveEvery = new System.Windows.Forms.Label();
            this.numSaveEvery = new System.Windows.Forms.NumericUpDown();
            this.lblInitFrom = new System.Windows.Forms.Label();
            this.txtInitFrom = new System.Windows.Forms.TextBox();
            this.lblTrain = new System.Windows.Forms.Label();
            this.cboTrain = new System.Windows.Forms.ComboBox();
            this.lblOutDir = new System.Windows.Forms.Label();
            this.txtOutDir = new System.Windows.Forms.TextBox();
            this.chkNoInstall = new System.Windows.Forms.CheckBox();
            this.chkLegacy = new System.Windows.Forms.CheckBox();
            this.chkLegacyShieldIsGrab = new System.Windows.Forms.CheckBox();
            this.lblApercu = new System.Windows.Forms.Label();
            this.txtApercu = new System.Windows.Forms.TextBox();
            this.btnLancer = new System.Windows.Forms.Button();
            this.btnAnnuler = new System.Windows.Forms.Button();
            ((System.ComponentModel.ISupportInitialize)(this.numEpochs)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.numLr)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.numValFraction)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.numButtonLossWeight)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.numStickLossWeight)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.numSaveEvery)).BeginInit();
            this.SuspendLayout();
            // 
            // lblDescription
            // 
            this.lblDescription.Location = new System.Drawing.Point(12, 12);
            this.lblDescription.Name = "lblDescription";
            this.lblDescription.Size = new System.Drawing.Size(536, 40);
            this.lblDescription.TabIndex = 0;
            this.lblDescription.Text = "Entraînement par imitation à partir des parties enregistrées avec record_human_play.py (fichiers .npz).";
            // 
            // lblData
            // 
            this.lblData.Location = new System.Drawing.Point(12, 66);
            this.lblData.Name = "lblData";
            this.lblData.Size = new System.Drawing.Size(200, 20);
            this.lblData.TabIndex = 1;
            this.lblData.Text = "Dossier des .npz (--data)";
            // 
            // txtData
            // 
            this.txtData.Location = new System.Drawing.Point(218, 62);
            this.txtData.Name = "txtData";
            this.txtData.Size = new System.Drawing.Size(290, 23);
            this.txtData.TabIndex = 2;
            this.txtData.Text = "data/human";
            this.txtData.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirData
            // 
            this.btnParcourirData.Location = new System.Drawing.Point(514, 61);
            this.btnParcourirData.Name = "btnParcourirData";
            this.btnParcourirData.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirData.TabIndex = 3;
            this.btnParcourirData.Text = "...";
            this.btnParcourirData.UseVisualStyleBackColor = true;
            this.btnParcourirData.Click += new System.EventHandler(this.btnParcourirData_Click);
            // 
            // lblConfig
            // 
            this.lblConfig.Location = new System.Drawing.Point(12, 98);
            this.lblConfig.Name = "lblConfig";
            this.lblConfig.Size = new System.Drawing.Size(200, 20);
            this.lblConfig.TabIndex = 4;
            this.lblConfig.Text = "Configuration (--config)";
            // 
            // txtConfig
            // 
            this.txtConfig.Location = new System.Drawing.Point(218, 94);
            this.txtConfig.Name = "txtConfig";
            this.txtConfig.Size = new System.Drawing.Size(290, 23);
            this.txtConfig.TabIndex = 5;
            this.txtConfig.Text = "config/default.yaml";
            this.txtConfig.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirConfig
            // 
            this.btnParcourirConfig.Location = new System.Drawing.Point(514, 93);
            this.btnParcourirConfig.Name = "btnParcourirConfig";
            this.btnParcourirConfig.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirConfig.TabIndex = 6;
            this.btnParcourirConfig.Text = "...";
            this.btnParcourirConfig.UseVisualStyleBackColor = true;
            this.btnParcourirConfig.Click += new System.EventHandler(this.btnParcourirConfig_Click);
            // 
            // lblEpochs
            // 
            this.lblEpochs.Location = new System.Drawing.Point(12, 130);
            this.lblEpochs.Name = "lblEpochs";
            this.lblEpochs.Size = new System.Drawing.Size(200, 20);
            this.lblEpochs.TabIndex = 7;
            this.lblEpochs.Text = "Epochs (--epochs)";
            // 
            // numEpochs
            // 
            this.numEpochs.Location = new System.Drawing.Point(218, 126);
            this.numEpochs.Maximum = new decimal(new int[] { 100000, 0, 0, 0 });
            this.numEpochs.Minimum = new decimal(new int[] { 1, 0, 0, 0 });
            this.numEpochs.Name = "numEpochs";
            this.numEpochs.Size = new System.Drawing.Size(120, 23);
            this.numEpochs.TabIndex = 8;
            this.numEpochs.Value = new decimal(new int[] { 20, 0, 0, 0 });
            this.numEpochs.ValueChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblLr
            // 
            this.lblLr.Location = new System.Drawing.Point(12, 162);
            this.lblLr.Name = "lblLr";
            this.lblLr.Size = new System.Drawing.Size(200, 20);
            this.lblLr.TabIndex = 9;
            this.lblLr.Text = "Learning rate (--lr)";
            // 
            // numLr
            // 
            this.numLr.DecimalPlaces = 6;
            this.numLr.Increment = new decimal(new int[] { 1, 0, 0, 262144 });
            this.numLr.Location = new System.Drawing.Point(218, 158);
            this.numLr.Maximum = new decimal(new int[] { 1, 0, 0, 0 });
            this.numLr.Minimum = new decimal(new int[] { 1, 0, 0, 393216 });
            this.numLr.Name = "numLr";
            this.numLr.Size = new System.Drawing.Size(120, 23);
            this.numLr.TabIndex = 10;
            this.numLr.Value = new decimal(new int[] { 3, 0, 0, 262144 });
            this.numLr.ValueChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblValFraction
            // 
            this.lblValFraction.Location = new System.Drawing.Point(12, 194);
            this.lblValFraction.Name = "lblValFraction";
            this.lblValFraction.Size = new System.Drawing.Size(200, 20);
            this.lblValFraction.TabIndex = 11;
            this.lblValFraction.Text = "Part validation (--val-fraction)";
            // 
            // numValFraction
            // 
            this.numValFraction.DecimalPlaces = 2;
            this.numValFraction.Increment = new decimal(new int[] { 5, 0, 0, 131072 });
            this.numValFraction.Location = new System.Drawing.Point(218, 190);
            this.numValFraction.Maximum = new decimal(new int[] { 9, 0, 0, 65536 });
            this.numValFraction.Minimum = new decimal(new int[] { 0, 0, 0, 0 });
            this.numValFraction.Name = "numValFraction";
            this.numValFraction.Size = new System.Drawing.Size(120, 23);
            this.numValFraction.TabIndex = 12;
            this.numValFraction.Value = new decimal(new int[] { 15, 0, 0, 131072 });
            this.numValFraction.ValueChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblButtonLossWeight
            // 
            this.lblButtonLossWeight.Location = new System.Drawing.Point(12, 226);
            this.lblButtonLossWeight.Name = "lblButtonLossWeight";
            this.lblButtonLossWeight.Size = new System.Drawing.Size(200, 20);
            this.lblButtonLossWeight.TabIndex = 13;
            this.lblButtonLossWeight.Text = "Poids perte boutons";
            // 
            // numButtonLossWeight
            // 
            this.numButtonLossWeight.DecimalPlaces = 2;
            this.numButtonLossWeight.Increment = new decimal(new int[] { 1, 0, 0, 65536 });
            this.numButtonLossWeight.Location = new System.Drawing.Point(218, 222);
            this.numButtonLossWeight.Maximum = new decimal(new int[] { 100, 0, 0, 0 });
            this.numButtonLossWeight.Minimum = new decimal(new int[] { 0, 0, 0, 0 });
            this.numButtonLossWeight.Name = "numButtonLossWeight";
            this.numButtonLossWeight.Size = new System.Drawing.Size(120, 23);
            this.numButtonLossWeight.TabIndex = 14;
            this.numButtonLossWeight.Value = new decimal(new int[] { 10, 0, 0, 65536 });
            this.numButtonLossWeight.ValueChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblStickLossWeight
            // 
            this.lblStickLossWeight.Location = new System.Drawing.Point(12, 258);
            this.lblStickLossWeight.Name = "lblStickLossWeight";
            this.lblStickLossWeight.Size = new System.Drawing.Size(200, 20);
            this.lblStickLossWeight.TabIndex = 15;
            this.lblStickLossWeight.Text = "Poids perte stick";
            // 
            // numStickLossWeight
            // 
            this.numStickLossWeight.DecimalPlaces = 2;
            this.numStickLossWeight.Increment = new decimal(new int[] { 1, 0, 0, 65536 });
            this.numStickLossWeight.Location = new System.Drawing.Point(218, 254);
            this.numStickLossWeight.Maximum = new decimal(new int[] { 100, 0, 0, 0 });
            this.numStickLossWeight.Minimum = new decimal(new int[] { 0, 0, 0, 0 });
            this.numStickLossWeight.Name = "numStickLossWeight";
            this.numStickLossWeight.Size = new System.Drawing.Size(120, 23);
            this.numStickLossWeight.TabIndex = 16;
            this.numStickLossWeight.Value = new decimal(new int[] { 10, 0, 0, 65536 });
            this.numStickLossWeight.ValueChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblSaveEvery
            // 
            this.lblSaveEvery.Location = new System.Drawing.Point(12, 290);
            this.lblSaveEvery.Name = "lblSaveEvery";
            this.lblSaveEvery.Size = new System.Drawing.Size(200, 20);
            this.lblSaveEvery.TabIndex = 17;
            this.lblSaveEvery.Text = "Sauvegarde tous les N epochs";
            // 
            // numSaveEvery
            // 
            this.numSaveEvery.Location = new System.Drawing.Point(218, 286);
            this.numSaveEvery.Maximum = new decimal(new int[] { 100000, 0, 0, 0 });
            this.numSaveEvery.Minimum = new decimal(new int[] { 1, 0, 0, 0 });
            this.numSaveEvery.Name = "numSaveEvery";
            this.numSaveEvery.Size = new System.Drawing.Size(120, 23);
            this.numSaveEvery.TabIndex = 18;
            this.numSaveEvery.Value = new decimal(new int[] { 5, 0, 0, 0 });
            this.numSaveEvery.ValueChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblInitFrom
            // 
            this.lblInitFrom.Location = new System.Drawing.Point(12, 322);
            this.lblInitFrom.Name = "lblInitFrom";
            this.lblInitFrom.Size = new System.Drawing.Size(200, 20);
            this.lblInitFrom.TabIndex = 23;
            this.lblInitFrom.Text = "Point de départ (--init-from)";
            // 
            // txtInitFrom
            // 
            this.txtInitFrom.Location = new System.Drawing.Point(218, 318);
            this.txtInitFrom.Name = "txtInitFrom";
            this.txtInitFrom.Size = new System.Drawing.Size(330, 23);
            this.txtInitFrom.TabIndex = 24;
            this.txtInitFrom.Text = "latest";
            this.txtInitFrom.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblTrain
            // 
            this.lblTrain.Location = new System.Drawing.Point(12, 354);
            this.lblTrain.Name = "lblTrain";
            this.lblTrain.Size = new System.Drawing.Size(200, 20);
            this.lblTrain.TabIndex = 25;
            this.lblTrain.Text = "Partie entraînée (--train)";
            // 
            // cboTrain
            // 
            this.cboTrain.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
            this.cboTrain.Items.AddRange(new object[] { "actor", "stick" });
            this.cboTrain.Location = new System.Drawing.Point(218, 350);
            this.cboTrain.Name = "cboTrain";
            this.cboTrain.Size = new System.Drawing.Size(120, 23);
            this.cboTrain.TabIndex = 26;
            this.cboTrain.SelectedIndex = 0;
            this.cboTrain.SelectedIndexChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblOutDir
            // 
            this.lblOutDir.Location = new System.Drawing.Point(12, 386);
            this.lblOutDir.Name = "lblOutDir";
            this.lblOutDir.Size = new System.Drawing.Size(200, 20);
            this.lblOutDir.TabIndex = 27;
            this.lblOutDir.Text = "Dossier de sortie (--out-dir)";
            // 
            // txtOutDir
            // 
            this.txtOutDir.Location = new System.Drawing.Point(218, 382);
            this.txtOutDir.Name = "txtOutDir";
            this.txtOutDir.Size = new System.Drawing.Size(330, 23);
            this.txtOutDir.TabIndex = 28;
            this.txtOutDir.Text = "models/imitation/";
            this.txtOutDir.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // chkNoInstall
            // 
            this.chkNoInstall.AutoSize = true;
            this.chkNoInstall.Location = new System.Drawing.Point(12, 416);
            this.chkNoInstall.Name = "chkNoInstall";
            this.chkNoInstall.TabIndex = 29;
            this.chkNoInstall.Text = "Ne pas installer le modèle pour la reprise RL (--no-install)";
            this.chkNoInstall.CheckedChanged += new System.EventHandler(this.Option_Changed);
            // 
            // chkLegacy
            // 
            this.chkLegacy.AutoSize = true;
            this.chkLegacy.Location = new System.Drawing.Point(12, 448);
            this.chkLegacy.Name = "chkLegacy";
            this.chkLegacy.TabIndex = 30;
            this.chkLegacy.Text = "Accepter les anciens enregistrements à obs 397 (--legacy)";
            this.chkLegacy.CheckedChanged += new System.EventHandler(this.Option_Changed);
            // 
            // chkLegacyShieldIsGrab
            // 
            this.chkLegacyShieldIsGrab.AutoSize = true;
            this.chkLegacyShieldIsGrab.Location = new System.Drawing.Point(12, 480);
            this.chkLegacyShieldIsGrab.Name = "chkLegacyShieldIsGrab";
            this.chkLegacyShieldIsGrab.TabIndex = 31;
            this.chkLegacyShieldIsGrab.Text = "Anciens fichiers : SHIELD = saisie (--legacy-shield-is-grab)";
            this.chkLegacyShieldIsGrab.CheckedChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblApercu
            // 
            this.lblApercu.AutoSize = true;
            this.lblApercu.Location = new System.Drawing.Point(12, 516);
            this.lblApercu.Name = "lblApercu";
            this.lblApercu.TabIndex = 19;
            this.lblApercu.Text = "Commande lancée :";
            // 
            // txtApercu
            // 
            this.txtApercu.Font = new System.Drawing.Font("Consolas", 9F);
            this.txtApercu.Location = new System.Drawing.Point(12, 536);
            this.txtApercu.Multiline = true;
            this.txtApercu.Name = "txtApercu";
            this.txtApercu.ReadOnly = true;
            this.txtApercu.Size = new System.Drawing.Size(536, 44);
            this.txtApercu.TabStop = false;
            this.txtApercu.TabIndex = 20;
            // 
            // btnLancer
            // 
            this.btnLancer.Location = new System.Drawing.Point(340, 590);
            this.btnLancer.Name = "btnLancer";
            this.btnLancer.Size = new System.Drawing.Size(100, 30);
            this.btnLancer.TabIndex = 21;
            this.btnLancer.Text = "Lancer";
            this.btnLancer.UseVisualStyleBackColor = true;
            this.btnLancer.Click += new System.EventHandler(this.btnLancer_Click);
            // 
            // btnAnnuler
            // 
            this.btnAnnuler.DialogResult = System.Windows.Forms.DialogResult.Cancel;
            this.btnAnnuler.Location = new System.Drawing.Point(448, 590);
            this.btnAnnuler.Name = "btnAnnuler";
            this.btnAnnuler.Size = new System.Drawing.Size(100, 30);
            this.btnAnnuler.TabIndex = 22;
            this.btnAnnuler.Text = "Annuler";
            this.btnAnnuler.UseVisualStyleBackColor = true;
            // 
            // FTrainImitation
            // 
            this.AcceptButton = this.btnLancer;
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.CancelButton = this.btnAnnuler;
            this.ClientSize = new System.Drawing.Size(560, 632);
            this.Controls.Add(this.lblDescription);
            this.Controls.Add(this.lblData);
            this.Controls.Add(this.txtData);
            this.Controls.Add(this.btnParcourirData);
            this.Controls.Add(this.lblConfig);
            this.Controls.Add(this.txtConfig);
            this.Controls.Add(this.btnParcourirConfig);
            this.Controls.Add(this.lblEpochs);
            this.Controls.Add(this.numEpochs);
            this.Controls.Add(this.lblLr);
            this.Controls.Add(this.numLr);
            this.Controls.Add(this.lblValFraction);
            this.Controls.Add(this.numValFraction);
            this.Controls.Add(this.lblButtonLossWeight);
            this.Controls.Add(this.numButtonLossWeight);
            this.Controls.Add(this.lblStickLossWeight);
            this.Controls.Add(this.numStickLossWeight);
            this.Controls.Add(this.lblSaveEvery);
            this.Controls.Add(this.numSaveEvery);
            this.Controls.Add(this.lblInitFrom);
            this.Controls.Add(this.txtInitFrom);
            this.Controls.Add(this.lblTrain);
            this.Controls.Add(this.cboTrain);
            this.Controls.Add(this.lblOutDir);
            this.Controls.Add(this.txtOutDir);
            this.Controls.Add(this.chkNoInstall);
            this.Controls.Add(this.chkLegacy);
            this.Controls.Add(this.chkLegacyShieldIsGrab);
            this.Controls.Add(this.lblApercu);
            this.Controls.Add(this.txtApercu);
            this.Controls.Add(this.btnLancer);
            this.Controls.Add(this.btnAnnuler);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.Name = "FTrainImitation";
            this.ShowIcon = false;
            this.ShowInTaskbar = false;
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterParent;
            this.Text = "train_imitation.py : behavior cloning";
            ((System.ComponentModel.ISupportInitialize)(this.numEpochs)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.numLr)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.numValFraction)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.numButtonLossWeight)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.numStickLossWeight)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.numSaveEvery)).EndInit();
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label lblDescription;
        private System.Windows.Forms.Label lblData;
        private System.Windows.Forms.TextBox txtData;
        private System.Windows.Forms.Button btnParcourirData;
        private System.Windows.Forms.Label lblConfig;
        private System.Windows.Forms.TextBox txtConfig;
        private System.Windows.Forms.Button btnParcourirConfig;
        private System.Windows.Forms.Label lblEpochs;
        private System.Windows.Forms.NumericUpDown numEpochs;
        private System.Windows.Forms.Label lblLr;
        private System.Windows.Forms.NumericUpDown numLr;
        private System.Windows.Forms.Label lblValFraction;
        private System.Windows.Forms.NumericUpDown numValFraction;
        private System.Windows.Forms.Label lblButtonLossWeight;
        private System.Windows.Forms.NumericUpDown numButtonLossWeight;
        private System.Windows.Forms.Label lblStickLossWeight;
        private System.Windows.Forms.NumericUpDown numStickLossWeight;
        private System.Windows.Forms.Label lblSaveEvery;
        private System.Windows.Forms.NumericUpDown numSaveEvery;
        private System.Windows.Forms.Label lblInitFrom;
        private System.Windows.Forms.TextBox txtInitFrom;
        private System.Windows.Forms.Label lblTrain;
        private System.Windows.Forms.ComboBox cboTrain;
        private System.Windows.Forms.Label lblOutDir;
        private System.Windows.Forms.TextBox txtOutDir;
        private System.Windows.Forms.CheckBox chkNoInstall;
        private System.Windows.Forms.CheckBox chkLegacy;
        private System.Windows.Forms.CheckBox chkLegacyShieldIsGrab;
        private System.Windows.Forms.Label lblApercu;
        private System.Windows.Forms.TextBox txtApercu;
        private System.Windows.Forms.Button btnLancer;
        private System.Windows.Forms.Button btnAnnuler;
    }
}
