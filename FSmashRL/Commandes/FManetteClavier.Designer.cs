namespace SmashRLGui
{
    partial class FManetteClavier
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
            this.lblTilt = new System.Windows.Forms.Label();
            this.numTilt = new System.Windows.Forms.NumericUpDown();
            this.lblInstance = new System.Windows.Forms.Label();
            this.numInstance = new System.Windows.Forms.NumericUpDown();
            this.lblPlayer = new System.Windows.Forms.Label();
            this.cboPlayer = new System.Windows.Forms.ComboBox();
            this.lblList = new System.Windows.Forms.Label();
            this.chkList = new System.Windows.Forms.CheckBox();
            this.lblApercu = new System.Windows.Forms.Label();
            this.txtApercu = new System.Windows.Forms.TextBox();
            this.btnLancer = new System.Windows.Forms.Button();
            this.btnAnnuler = new System.Windows.Forms.Button();
            ((System.ComponentModel.ISupportInitialize)(this.numTilt)).BeginInit();
            ((System.ComponentModel.ISupportInitialize)(this.numInstance)).BeginInit();
            this.SuspendLayout();
            // 
            // lblDescription
            // 
            this.lblDescription.Location = new System.Drawing.Point(12, 12);
            this.lblDescription.Name = "lblDescription";
            this.lblDescription.Size = new System.Drawing.Size(536, 40);
            this.lblDescription.TabIndex = 0;
            this.lblDescription.Text = "Pilote la manette virtuelle SmashRL au clavier (touches captées globalement). Ne jamais le lancer pendant un entraînement sur la même instance (deux écrivains).";
            // 
            // lblTilt
            // 
            this.lblTilt.Location = new System.Drawing.Point(12, 66);
            this.lblTilt.Name = "lblTilt";
            this.lblTilt.Size = new System.Drawing.Size(200, 20);
            this.lblTilt.TabIndex = 1;
            this.lblTilt.Text = "Force du tilt (--tilt)";
            // 
            // numTilt
            // 
            this.numTilt.DecimalPlaces = 2;
            this.numTilt.Increment = new decimal(new int[] { 5, 0, 0, 131072 });
            this.numTilt.Location = new System.Drawing.Point(218, 62);
            this.numTilt.Maximum = new decimal(new int[] { 1, 0, 0, 0 });
            this.numTilt.Minimum = new decimal(new int[] { 5, 0, 0, 131072 });
            this.numTilt.Name = "numTilt";
            this.numTilt.Size = new System.Drawing.Size(120, 23);
            this.numTilt.TabIndex = 2;
            this.numTilt.Value = new decimal(new int[] { 5, 0, 0, 65536 });
            this.numTilt.ValueChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblInstance
            // 
            this.lblInstance.Location = new System.Drawing.Point(12, 98);
            this.lblInstance.Name = "lblInstance";
            this.lblInstance.Size = new System.Drawing.Size(200, 20);
            this.lblInstance.TabIndex = 3;
            this.lblInstance.Text = "Instance Ryujinx (--instance)";
            // 
            // numInstance
            // 
            this.numInstance.Location = new System.Drawing.Point(218, 94);
            this.numInstance.Maximum = new decimal(new int[] { 15, 0, 0, 0 });
            this.numInstance.Minimum = new decimal(new int[] { 0, 0, 0, 0 });
            this.numInstance.Name = "numInstance";
            this.numInstance.Size = new System.Drawing.Size(120, 23);
            this.numInstance.TabIndex = 4;
            this.numInstance.Value = new decimal(new int[] { 0, 0, 0, 0 });
            this.numInstance.ValueChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblPlayer
            // 
            this.lblPlayer.Location = new System.Drawing.Point(12, 130);
            this.lblPlayer.Name = "lblPlayer";
            this.lblPlayer.Size = new System.Drawing.Size(200, 20);
            this.lblPlayer.TabIndex = 5;
            this.lblPlayer.Text = "Manette (--player)";
            // 
            // cboPlayer
            // 
            this.cboPlayer.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
            this.cboPlayer.Items.AddRange(new object[] { "1 : SmashRL Virtual Gamepad", "2 : SmashRL Virtual Gamepad P2" });
            this.cboPlayer.Location = new System.Drawing.Point(218, 126);
            this.cboPlayer.Name = "cboPlayer";
            this.cboPlayer.Size = new System.Drawing.Size(330, 23);
            this.cboPlayer.TabIndex = 6;
            this.cboPlayer.SelectedIndexChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblList
            // 
            this.lblList.Location = new System.Drawing.Point(12, 162);
            this.lblList.Name = "lblList";
            this.lblList.Size = new System.Drawing.Size(200, 20);
            this.lblList.TabIndex = 7;
            this.lblList.Text = "Lister seulement (--list)";
            // 
            // chkList
            // 
            this.chkList.AutoSize = true;
            this.chkList.Location = new System.Drawing.Point(218, 161);
            this.chkList.Name = "chkList";
            this.chkList.TabIndex = 8;
            this.chkList.Text = "Afficher les Ryujinx ouverts et leur instance, puis quitter";
            this.chkList.UseVisualStyleBackColor = true;
            this.chkList.CheckedChanged += new System.EventHandler(this.Option_Changed);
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
            // FManetteClavier
            // 
            this.AcceptButton = this.btnLancer;
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.CancelButton = this.btnAnnuler;
            this.ClientSize = new System.Drawing.Size(560, 312);
            this.Controls.Add(this.lblDescription);
            this.Controls.Add(this.lblTilt);
            this.Controls.Add(this.numTilt);
            this.Controls.Add(this.lblInstance);
            this.Controls.Add(this.numInstance);
            this.Controls.Add(this.lblPlayer);
            this.Controls.Add(this.cboPlayer);
            this.Controls.Add(this.lblList);
            this.Controls.Add(this.chkList);
            this.Controls.Add(this.lblApercu);
            this.Controls.Add(this.txtApercu);
            this.Controls.Add(this.btnLancer);
            this.Controls.Add(this.btnAnnuler);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.Name = "FManetteClavier";
            this.ShowIcon = false;
            this.ShowInTaskbar = false;
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterParent;
            this.Text = "manette_clavier.py : jouer au clavier";
            ((System.ComponentModel.ISupportInitialize)(this.numTilt)).EndInit();
            ((System.ComponentModel.ISupportInitialize)(this.numInstance)).EndInit();
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label lblDescription;
        private System.Windows.Forms.Label lblTilt;
        private System.Windows.Forms.NumericUpDown numTilt;
        private System.Windows.Forms.Label lblInstance;
        private System.Windows.Forms.NumericUpDown numInstance;
        private System.Windows.Forms.Label lblPlayer;
        private System.Windows.Forms.ComboBox cboPlayer;
        private System.Windows.Forms.Label lblList;
        private System.Windows.Forms.CheckBox chkList;
        private System.Windows.Forms.Label lblApercu;
        private System.Windows.Forms.TextBox txtApercu;
        private System.Windows.Forms.Button btnLancer;
        private System.Windows.Forms.Button btnAnnuler;
    }
}
