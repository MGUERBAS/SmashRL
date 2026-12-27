namespace SmashRLGui
{
    partial class FExtractAcmdHitboxes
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
            this.lblScripts = new System.Windows.Forms.Label();
            this.txtScripts = new System.Windows.Forms.TextBox();
            this.btnParcourirScripts = new System.Windows.Forms.Button();
            this.lblMotionLists = new System.Windows.Forms.Label();
            this.txtMotionLists = new System.Windows.Forms.TextBox();
            this.btnParcourirMotionLists = new System.Windows.Forms.Button();
            this.lblLuaConst = new System.Windows.Forms.Label();
            this.txtLuaConst = new System.Windows.Forms.TextBox();
            this.btnParcourirLuaConst = new System.Windows.Forms.Button();
            this.lblOut = new System.Windows.Forms.Label();
            this.txtOut = new System.Windows.Forms.TextBox();
            this.btnParcourirOut = new System.Windows.Forms.Button();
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
            this.lblDescription.Text = "Dump ACMD vers la table des hitbox par coup et par frame (config/acmd_hitboxes.json), à partir de SSBU-Dumped-Scripts, SSBU-Dumped-Motion-Lists et lua_const.rs.";
            // 
            // lblScripts
            // 
            this.lblScripts.Location = new System.Drawing.Point(12, 66);
            this.lblScripts.Name = "lblScripts";
            this.lblScripts.Size = new System.Drawing.Size(200, 20);
            this.lblScripts.TabIndex = 1;
            this.lblScripts.Text = "Dossier smashline/ (--scripts)";
            // 
            // txtScripts
            // 
            this.txtScripts.Location = new System.Drawing.Point(218, 62);
            this.txtScripts.Name = "txtScripts";
            this.txtScripts.Size = new System.Drawing.Size(290, 23);
            this.txtScripts.TabIndex = 2;
            this.txtScripts.Text = "";
            this.txtScripts.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirScripts
            // 
            this.btnParcourirScripts.Location = new System.Drawing.Point(514, 61);
            this.btnParcourirScripts.Name = "btnParcourirScripts";
            this.btnParcourirScripts.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirScripts.TabIndex = 3;
            this.btnParcourirScripts.Text = "...";
            this.btnParcourirScripts.UseVisualStyleBackColor = true;
            this.btnParcourirScripts.Click += new System.EventHandler(this.btnParcourirScripts_Click);
            // 
            // lblMotionLists
            // 
            this.lblMotionLists.Location = new System.Drawing.Point(12, 98);
            this.lblMotionLists.Name = "lblMotionLists";
            this.lblMotionLists.Size = new System.Drawing.Size(200, 20);
            this.lblMotionLists.TabIndex = 4;
            this.lblMotionLists.Text = "Dossier fighter/ (--motion-lists)";
            // 
            // txtMotionLists
            // 
            this.txtMotionLists.Location = new System.Drawing.Point(218, 94);
            this.txtMotionLists.Name = "txtMotionLists";
            this.txtMotionLists.Size = new System.Drawing.Size(290, 23);
            this.txtMotionLists.TabIndex = 5;
            this.txtMotionLists.Text = "";
            this.txtMotionLists.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirMotionLists
            // 
            this.btnParcourirMotionLists.Location = new System.Drawing.Point(514, 93);
            this.btnParcourirMotionLists.Name = "btnParcourirMotionLists";
            this.btnParcourirMotionLists.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirMotionLists.TabIndex = 6;
            this.btnParcourirMotionLists.Text = "...";
            this.btnParcourirMotionLists.UseVisualStyleBackColor = true;
            this.btnParcourirMotionLists.Click += new System.EventHandler(this.btnParcourirMotionLists_Click);
            // 
            // lblLuaConst
            // 
            this.lblLuaConst.Location = new System.Drawing.Point(12, 130);
            this.lblLuaConst.Name = "lblLuaConst";
            this.lblLuaConst.Size = new System.Drawing.Size(200, 20);
            this.lblLuaConst.TabIndex = 7;
            this.lblLuaConst.Text = "lua_const.rs (--lua-const)";
            // 
            // txtLuaConst
            // 
            this.txtLuaConst.Location = new System.Drawing.Point(218, 126);
            this.txtLuaConst.Name = "txtLuaConst";
            this.txtLuaConst.Size = new System.Drawing.Size(290, 23);
            this.txtLuaConst.TabIndex = 8;
            this.txtLuaConst.Text = "";
            this.txtLuaConst.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirLuaConst
            // 
            this.btnParcourirLuaConst.Location = new System.Drawing.Point(514, 125);
            this.btnParcourirLuaConst.Name = "btnParcourirLuaConst";
            this.btnParcourirLuaConst.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirLuaConst.TabIndex = 9;
            this.btnParcourirLuaConst.Text = "...";
            this.btnParcourirLuaConst.UseVisualStyleBackColor = true;
            this.btnParcourirLuaConst.Click += new System.EventHandler(this.btnParcourirLuaConst_Click);
            // 
            // lblOut
            // 
            this.lblOut.Location = new System.Drawing.Point(12, 162);
            this.lblOut.Name = "lblOut";
            this.lblOut.Size = new System.Drawing.Size(200, 20);
            this.lblOut.TabIndex = 10;
            this.lblOut.Text = "Sortie (--out)";
            // 
            // txtOut
            // 
            this.txtOut.Location = new System.Drawing.Point(218, 158);
            this.txtOut.Name = "txtOut";
            this.txtOut.Size = new System.Drawing.Size(290, 23);
            this.txtOut.TabIndex = 11;
            this.txtOut.Text = "";
            this.txtOut.PlaceholderText = "vide = config/acmd_hitboxes.json";
            this.txtOut.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirOut
            // 
            this.btnParcourirOut.Location = new System.Drawing.Point(514, 157);
            this.btnParcourirOut.Name = "btnParcourirOut";
            this.btnParcourirOut.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirOut.TabIndex = 12;
            this.btnParcourirOut.Text = "...";
            this.btnParcourirOut.UseVisualStyleBackColor = true;
            this.btnParcourirOut.Click += new System.EventHandler(this.btnParcourirOut_Click);
            // 
            // lblApercu
            // 
            this.lblApercu.AutoSize = true;
            this.lblApercu.Location = new System.Drawing.Point(12, 196);
            this.lblApercu.Name = "lblApercu";
            this.lblApercu.TabIndex = 13;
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
            this.txtApercu.TabIndex = 14;
            // 
            // btnLancer
            // 
            this.btnLancer.Location = new System.Drawing.Point(340, 270);
            this.btnLancer.Name = "btnLancer";
            this.btnLancer.Size = new System.Drawing.Size(100, 30);
            this.btnLancer.TabIndex = 15;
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
            this.btnAnnuler.TabIndex = 16;
            this.btnAnnuler.Text = "Annuler";
            this.btnAnnuler.UseVisualStyleBackColor = true;
            // 
            // FExtractAcmdHitboxes
            // 
            this.AcceptButton = this.btnLancer;
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.CancelButton = this.btnAnnuler;
            this.ClientSize = new System.Drawing.Size(560, 312);
            this.Controls.Add(this.lblDescription);
            this.Controls.Add(this.lblScripts);
            this.Controls.Add(this.txtScripts);
            this.Controls.Add(this.btnParcourirScripts);
            this.Controls.Add(this.lblMotionLists);
            this.Controls.Add(this.txtMotionLists);
            this.Controls.Add(this.btnParcourirMotionLists);
            this.Controls.Add(this.lblLuaConst);
            this.Controls.Add(this.txtLuaConst);
            this.Controls.Add(this.btnParcourirLuaConst);
            this.Controls.Add(this.lblOut);
            this.Controls.Add(this.txtOut);
            this.Controls.Add(this.btnParcourirOut);
            this.Controls.Add(this.lblApercu);
            this.Controls.Add(this.txtApercu);
            this.Controls.Add(this.btnLancer);
            this.Controls.Add(this.btnAnnuler);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.Name = "FExtractAcmdHitboxes";
            this.ShowIcon = false;
            this.ShowInTaskbar = false;
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterParent;
            this.Text = "extract_acmd_hitboxes.py : table des hitbox ACMD";

            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label lblDescription;
        private System.Windows.Forms.Label lblScripts;
        private System.Windows.Forms.TextBox txtScripts;
        private System.Windows.Forms.Button btnParcourirScripts;
        private System.Windows.Forms.Label lblMotionLists;
        private System.Windows.Forms.TextBox txtMotionLists;
        private System.Windows.Forms.Button btnParcourirMotionLists;
        private System.Windows.Forms.Label lblLuaConst;
        private System.Windows.Forms.TextBox txtLuaConst;
        private System.Windows.Forms.Button btnParcourirLuaConst;
        private System.Windows.Forms.Label lblOut;
        private System.Windows.Forms.TextBox txtOut;
        private System.Windows.Forms.Button btnParcourirOut;
        private System.Windows.Forms.Label lblApercu;
        private System.Windows.Forms.TextBox txtApercu;
        private System.Windows.Forms.Button btnLancer;
        private System.Windows.Forms.Button btnAnnuler;
    }
}
