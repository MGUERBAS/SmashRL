namespace SmashRLGui
{
    partial class FExtractHurtboxes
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
            this.lblEntrees = new System.Windows.Forms.Label();
            this.txtEntrees = new System.Windows.Forms.TextBox();
            this.lblFighterDir = new System.Windows.Forms.Label();
            this.txtFighterDir = new System.Windows.Forms.TextBox();
            this.btnParcourirFighterDir = new System.Windows.Forms.Button();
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
            this.lblDescription.Size = new System.Drawing.Size(536, 57);
            this.lblDescription.TabIndex = 0;
            this.lblDescription.Text = "Extrait les hurtboxes des fichiers vl.prc (config/hurtboxes.yaml + hurtbox_table.rs). Donne soit des entrées nom=chemin (une par ligne), soit le dossier fighter extrait du data.arc.";
            // 
            // lblEntrees
            // 
            this.lblEntrees.Location = new System.Drawing.Point(12, 83);
            this.lblEntrees.Name = "lblEntrees";
            this.lblEntrees.Size = new System.Drawing.Size(200, 20);
            this.lblEntrees.TabIndex = 1;
            this.lblEntrees.Text = "Entrées nom=chemin\\vl.prc";
            // 
            // txtEntrees
            // 
            this.txtEntrees.Location = new System.Drawing.Point(218, 79);
            this.txtEntrees.Name = "txtEntrees";
            this.txtEntrees.Size = new System.Drawing.Size(330, 80);
            this.txtEntrees.TabIndex = 2;
            this.txtEntrees.Text = "";
            this.txtEntrees.Multiline = true;
            this.txtEntrees.ScrollBars = System.Windows.Forms.ScrollBars.Vertical;
            this.txtEntrees.AcceptsReturn = true;
            this.txtEntrees.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // lblFighterDir
            // 
            this.lblFighterDir.Location = new System.Drawing.Point(12, 173);
            this.lblFighterDir.Name = "lblFighterDir";
            this.lblFighterDir.Size = new System.Drawing.Size(200, 20);
            this.lblFighterDir.TabIndex = 3;
            this.lblFighterDir.Text = "Dossier fighter (--fighter-dir)";
            // 
            // txtFighterDir
            // 
            this.txtFighterDir.Location = new System.Drawing.Point(218, 169);
            this.txtFighterDir.Name = "txtFighterDir";
            this.txtFighterDir.Size = new System.Drawing.Size(290, 23);
            this.txtFighterDir.TabIndex = 4;
            this.txtFighterDir.Text = "";
            this.txtFighterDir.TextChanged += new System.EventHandler(this.Option_Changed);
            // 
            // btnParcourirFighterDir
            // 
            this.btnParcourirFighterDir.Location = new System.Drawing.Point(514, 168);
            this.btnParcourirFighterDir.Name = "btnParcourirFighterDir";
            this.btnParcourirFighterDir.Size = new System.Drawing.Size(34, 25);
            this.btnParcourirFighterDir.TabIndex = 5;
            this.btnParcourirFighterDir.Text = "...";
            this.btnParcourirFighterDir.UseVisualStyleBackColor = true;
            this.btnParcourirFighterDir.Click += new System.EventHandler(this.btnParcourirFighterDir_Click);
            // 
            // lblApercu
            // 
            this.lblApercu.AutoSize = true;
            this.lblApercu.Location = new System.Drawing.Point(12, 207);
            this.lblApercu.Name = "lblApercu";
            this.lblApercu.TabIndex = 6;
            this.lblApercu.Text = "Commande lancée :";
            // 
            // txtApercu
            // 
            this.txtApercu.Font = new System.Drawing.Font("Consolas", 9F);
            this.txtApercu.Location = new System.Drawing.Point(12, 227);
            this.txtApercu.Multiline = true;
            this.txtApercu.Name = "txtApercu";
            this.txtApercu.ReadOnly = true;
            this.txtApercu.Size = new System.Drawing.Size(536, 44);
            this.txtApercu.TabStop = false;
            this.txtApercu.TabIndex = 7;
            // 
            // btnLancer
            // 
            this.btnLancer.Location = new System.Drawing.Point(340, 281);
            this.btnLancer.Name = "btnLancer";
            this.btnLancer.Size = new System.Drawing.Size(100, 30);
            this.btnLancer.TabIndex = 8;
            this.btnLancer.Text = "Lancer";
            this.btnLancer.UseVisualStyleBackColor = true;
            this.btnLancer.Click += new System.EventHandler(this.btnLancer_Click);
            // 
            // btnAnnuler
            // 
            this.btnAnnuler.DialogResult = System.Windows.Forms.DialogResult.Cancel;
            this.btnAnnuler.Location = new System.Drawing.Point(448, 281);
            this.btnAnnuler.Name = "btnAnnuler";
            this.btnAnnuler.Size = new System.Drawing.Size(100, 30);
            this.btnAnnuler.TabIndex = 9;
            this.btnAnnuler.Text = "Annuler";
            this.btnAnnuler.UseVisualStyleBackColor = true;
            // 
            // FExtractHurtboxes
            // 
            this.AcceptButton = this.btnLancer;
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.CancelButton = this.btnAnnuler;
            this.ClientSize = new System.Drawing.Size(560, 323);
            this.Controls.Add(this.lblDescription);
            this.Controls.Add(this.lblEntrees);
            this.Controls.Add(this.txtEntrees);
            this.Controls.Add(this.lblFighterDir);
            this.Controls.Add(this.txtFighterDir);
            this.Controls.Add(this.btnParcourirFighterDir);
            this.Controls.Add(this.lblApercu);
            this.Controls.Add(this.txtApercu);
            this.Controls.Add(this.btnLancer);
            this.Controls.Add(this.btnAnnuler);
            this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.Name = "FExtractHurtboxes";
            this.ShowIcon = false;
            this.ShowInTaskbar = false;
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterParent;
            this.Text = "extract_hurtboxes.py : hurtboxes depuis vl.prc";

            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.Label lblDescription;
        private System.Windows.Forms.Label lblEntrees;
        private System.Windows.Forms.TextBox txtEntrees;
        private System.Windows.Forms.Label lblFighterDir;
        private System.Windows.Forms.TextBox txtFighterDir;
        private System.Windows.Forms.Button btnParcourirFighterDir;
        private System.Windows.Forms.Label lblApercu;
        private System.Windows.Forms.TextBox txtApercu;
        private System.Windows.Forms.Button btnLancer;
        private System.Windows.Forms.Button btnAnnuler;
    }
}
