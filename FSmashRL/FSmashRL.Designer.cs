namespace SmashRLGui
{
    partial class FSmashRL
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
            this.components = new System.ComponentModel.Container();
            this.menuStrip = new System.Windows.Forms.MenuStrip();
            this.mnuFichier = new System.Windows.Forms.ToolStripMenuItem();
            this.mnuOuvrirDossier = new System.Windows.Forms.ToolStripMenuItem();
            this.mnuParametres = new System.Windows.Forms.ToolStripMenuItem();
            this.toolStripSeparator1 = new System.Windows.Forms.ToolStripSeparator();
            this.mnuQuitter = new System.Windows.Forms.ToolStripMenuItem();
            this.mnuAffichage = new System.Windows.Forms.ToolStripMenuItem();
            this.mnuAfficherConsoles = new System.Windows.Forms.ToolStripMenuItem();
            this.mnuConsolesSeparees = new System.Windows.Forms.ToolStripMenuItem();
            this.mnuToutRattacher = new System.Windows.Forms.ToolStripMenuItem();
            this.toolStripSeparator2 = new System.Windows.Forms.ToolStripSeparator();
            this.mnuFermerTerminees = new System.Windows.Forms.ToolStripMenuItem();
            this.mnuScripts = new System.Windows.Forms.ToolStripMenuItem();
            this.mnuConsoleExterne = new System.Windows.Forms.ToolStripMenuItem();
            this.mnuArreterTout = new System.Windows.Forms.ToolStripMenuItem();
            this.splitPrincipal = new System.Windows.Forms.SplitContainer();
            this.flpCommandes = new System.Windows.Forms.FlowLayoutPanel();
            this.tabConsoles = new System.Windows.Forms.TabControl();
            this.toolTip = new System.Windows.Forms.ToolTip(this.components);
            this.statusStrip = new System.Windows.Forms.StatusStrip();
            this.lblStatut = new System.Windows.Forms.ToolStripStatusLabel();
            this.grpEntrainement = new System.Windows.Forms.GroupBox();
            this.flpEntrainement = new System.Windows.Forms.FlowLayoutPanel();
            this.btnMainPy = new System.Windows.Forms.Button();
            this.btnTrain = new System.Windows.Forms.Button();
            this.btnTrainImitation = new System.Windows.Forms.Button();
            this.btnRecordHumanPlay = new System.Windows.Forms.Button();
            this.grpRyujinx = new System.Windows.Forms.GroupBox();
            this.flpRyujinx = new System.Windows.Forms.FlowLayoutPanel();
            this.btnPreparerInstances = new System.Windows.Forms.Button();
            this.btnLancerRyujinx = new System.Windows.Forms.Button();
            this.btnManetteClavier = new System.Windows.Forms.Button();
            this.grpDiagnostics = new System.Windows.Forms.GroupBox();
            this.flpDiagnostics = new System.Windows.Forms.FlowLayoutPanel();
            this.btnDiagHurtbox = new System.Windows.Forms.Button();
            this.btnDiagHitbox = new System.Windows.Forms.Button();
            this.btnDiagProjectilesV16 = new System.Windows.Forms.Button();
            this.btnDiagFrameData = new System.Windows.Forms.Button();
            this.btnDiagTechniques = new System.Windows.Forms.Button();
            this.btnDiagReadProjectiles = new System.Windows.Forms.Button();
            this.btnDiagScanProjectiles = new System.Windows.Forms.Button();
            this.btnDiagLiveMod = new System.Windows.Forms.Button();
            this.btnDiagLive = new System.Windows.Forms.Button();
            this.btnDiagMotionKind = new System.Windows.Forms.Button();
            this.btnDiagTestShieldMapping = new System.Windows.Forms.Button();
            this.btnDiagLogPositions = new System.Windows.Forms.Button();
            this.btnDiagFindAllCandidates = new System.Windows.Forms.Button();
            this.grpDonnees = new System.Windows.Forms.GroupBox();
            this.flpDonnees = new System.Windows.Forms.FlowLayoutPanel();
            this.btnExtractAcmdHitboxes = new System.Windows.Forms.Button();
            this.btnExtractHurtboxes = new System.Windows.Forms.Button();
            this.btnExtractCharacterTraits = new System.Windows.Forms.Button();
            this.btnScrapeUltimateFrameData = new System.Windows.Forms.Button();
            this.btnSsbwikiScraper = new System.Windows.Forms.Button();
            this.btnScrapeSsbwikiTechniques = new System.Windows.Forms.Button();
            this.btnScrapeSmashtucesFr = new System.Windows.Forms.Button();
            ((System.ComponentModel.ISupportInitialize)(this.splitPrincipal)).BeginInit();
            this.splitPrincipal.Panel1.SuspendLayout();
            this.splitPrincipal.Panel2.SuspendLayout();
            this.splitPrincipal.SuspendLayout();
            this.menuStrip.SuspendLayout();
            this.statusStrip.SuspendLayout();
            this.flpCommandes.SuspendLayout();
            this.SuspendLayout();
            // 
            // menuStrip
            // 
            this.menuStrip.Items.AddRange(new System.Windows.Forms.ToolStripItem[] { this.mnuFichier, this.mnuAffichage, this.mnuScripts });
            this.menuStrip.Location = new System.Drawing.Point(0, 0);
            this.menuStrip.Name = "menuStrip";
            this.menuStrip.Size = new System.Drawing.Size(1100, 24);
            this.menuStrip.TabIndex = 0;
            // 
            // mnuFichier
            // 
            this.mnuFichier.DropDownItems.AddRange(new System.Windows.Forms.ToolStripItem[] { this.mnuOuvrirDossier, this.mnuParametres, this.toolStripSeparator1, this.mnuQuitter });
            this.mnuFichier.Name = "mnuFichier";
            this.mnuFichier.Text = "&Fichier";
            // 
            // mnuOuvrirDossier
            // 
            this.mnuOuvrirDossier.Name = "mnuOuvrirDossier";
            this.mnuOuvrirDossier.Text = "Ouvrir le dossier SmashRL";
            this.mnuOuvrirDossier.Click += new System.EventHandler(this.mnuOuvrirDossier_Click);
            // 
            // mnuParametres
            // 
            this.mnuParametres.Name = "mnuParametres";
            this.mnuParametres.Text = "&Paramètres...";
            this.mnuParametres.Click += new System.EventHandler(this.mnuParametres_Click);
            // 
            // toolStripSeparator1
            // 
            this.toolStripSeparator1.Name = "toolStripSeparator1";
            // 
            // mnuQuitter
            // 
            this.mnuQuitter.Name = "mnuQuitter";
            this.mnuQuitter.Text = "&Quitter";
            this.mnuQuitter.Click += new System.EventHandler(this.mnuQuitter_Click);
            // 
            // mnuAffichage
            // 
            this.mnuAffichage.DropDownItems.AddRange(new System.Windows.Forms.ToolStripItem[] { this.mnuAfficherConsoles, this.mnuConsolesSeparees, this.mnuToutRattacher, this.toolStripSeparator2, this.mnuFermerTerminees });
            this.mnuAffichage.Name = "mnuAffichage";
            this.mnuAffichage.Text = "&Affichage";
            // 
            // mnuAfficherConsoles
            // 
            this.mnuAfficherConsoles.CheckOnClick = true;
            this.mnuAfficherConsoles.Name = "mnuAfficherConsoles";
            this.mnuAfficherConsoles.Text = "Afficher les consoles";
            this.mnuAfficherConsoles.CheckedChanged += new System.EventHandler(this.mnuAfficherConsoles_CheckedChanged);
            // 
            // mnuConsolesSeparees
            // 
            this.mnuConsolesSeparees.CheckOnClick = true;
            this.mnuConsolesSeparees.Name = "mnuConsolesSeparees";
            this.mnuConsolesSeparees.Text = "Consoles dans une fenêtre séparée";
            this.mnuConsolesSeparees.CheckedChanged += new System.EventHandler(this.mnuConsolesSeparees_CheckedChanged);
            // 
            // mnuToutRattacher
            // 
            this.mnuToutRattacher.Name = "mnuToutRattacher";
            this.mnuToutRattacher.Text = "Rattacher toutes les consoles";
            this.mnuToutRattacher.Click += new System.EventHandler(this.mnuToutRattacher_Click);
            // 
            // toolStripSeparator2
            // 
            this.toolStripSeparator2.Name = "toolStripSeparator2";
            // 
            // mnuFermerTerminees
            // 
            this.mnuFermerTerminees.Name = "mnuFermerTerminees";
            this.mnuFermerTerminees.Text = "Fermer les consoles terminées";
            this.mnuFermerTerminees.Click += new System.EventHandler(this.mnuFermerTerminees_Click);
            // 
            // mnuScripts
            // 
            this.mnuScripts.DropDownItems.AddRange(new System.Windows.Forms.ToolStripItem[] { this.mnuConsoleExterne, this.mnuArreterTout });
            this.mnuScripts.Name = "mnuScripts";
            this.mnuScripts.Text = "&Scripts";
            // 
            // mnuConsoleExterne
            // 
            this.mnuConsoleExterne.CheckOnClick = true;
            this.mnuConsoleExterne.Name = "mnuConsoleExterne";
            this.mnuConsoleExterne.Text = "Lancer dans une console Windows externe";
            this.mnuConsoleExterne.CheckedChanged += new System.EventHandler(this.mnuConsoleExterne_CheckedChanged);
            // 
            // mnuArreterTout
            // 
            this.mnuArreterTout.Name = "mnuArreterTout";
            this.mnuArreterTout.Text = "Arrêter tous les scripts";
            this.mnuArreterTout.Click += new System.EventHandler(this.mnuArreterTout_Click);
            // 
            // splitPrincipal
            // 
            this.splitPrincipal.Dock = System.Windows.Forms.DockStyle.Fill;
            this.splitPrincipal.Location = new System.Drawing.Point(0, 24);
            this.splitPrincipal.Name = "splitPrincipal";
            this.splitPrincipal.Orientation = System.Windows.Forms.Orientation.Horizontal;
            this.splitPrincipal.Panel1.Controls.Add(this.flpCommandes);
            this.splitPrincipal.Panel2.Controls.Add(this.tabConsoles);
            this.splitPrincipal.Size = new System.Drawing.Size(1100, 834);
            this.splitPrincipal.SplitterDistance = 490;
            this.splitPrincipal.TabIndex = 1;
            // 
            // flpCommandes
            // 
            this.flpCommandes.AutoScroll = true;
            this.flpCommandes.Controls.Add(this.grpEntrainement);
            this.flpCommandes.Controls.Add(this.grpRyujinx);
            this.flpCommandes.Controls.Add(this.grpDiagnostics);
            this.flpCommandes.Controls.Add(this.grpDonnees);
            this.flpCommandes.Dock = System.Windows.Forms.DockStyle.Fill;
            this.flpCommandes.Location = new System.Drawing.Point(0, 0);
            this.flpCommandes.Name = "flpCommandes";
            this.flpCommandes.Padding = new System.Windows.Forms.Padding(6);
            this.flpCommandes.Size = new System.Drawing.Size(1100, 490);
            this.flpCommandes.TabIndex = 0;
            // 
            // grpEntrainement
            // 
            this.grpEntrainement.AutoSize = true;
            this.grpEntrainement.AutoSizeMode = System.Windows.Forms.AutoSizeMode.GrowAndShrink;
            this.grpEntrainement.Controls.Add(this.flpEntrainement);
            this.grpEntrainement.Margin = new System.Windows.Forms.Padding(6);
            this.grpEntrainement.Name = "grpEntrainement";
            this.grpEntrainement.Padding = new System.Windows.Forms.Padding(6);
            this.grpEntrainement.TabStop = false;
            this.grpEntrainement.Text = "Entraînement et jeu";
            // 
            // flpEntrainement
            // 
            this.flpEntrainement.AutoSize = true;
            this.flpEntrainement.AutoSizeMode = System.Windows.Forms.AutoSizeMode.GrowAndShrink;
            this.flpEntrainement.Controls.Add(this.btnMainPy);
            this.flpEntrainement.Controls.Add(this.btnTrain);
            this.flpEntrainement.Controls.Add(this.btnTrainImitation);
            this.flpEntrainement.Controls.Add(this.btnRecordHumanPlay);
            this.flpEntrainement.FlowDirection = System.Windows.Forms.FlowDirection.TopDown;
            this.flpEntrainement.Location = new System.Drawing.Point(9, 25);
            this.flpEntrainement.Name = "flpEntrainement";
            this.flpEntrainement.WrapContents = false;
            // 
            // grpRyujinx
            // 
            this.grpRyujinx.AutoSize = true;
            this.grpRyujinx.AutoSizeMode = System.Windows.Forms.AutoSizeMode.GrowAndShrink;
            this.grpRyujinx.Controls.Add(this.flpRyujinx);
            this.grpRyujinx.Margin = new System.Windows.Forms.Padding(6);
            this.grpRyujinx.Name = "grpRyujinx";
            this.grpRyujinx.Padding = new System.Windows.Forms.Padding(6);
            this.grpRyujinx.TabStop = false;
            this.grpRyujinx.Text = "Ryujinx et manette";
            // 
            // flpRyujinx
            // 
            this.flpRyujinx.AutoSize = true;
            this.flpRyujinx.AutoSizeMode = System.Windows.Forms.AutoSizeMode.GrowAndShrink;
            this.flpRyujinx.Controls.Add(this.btnPreparerInstances);
            this.flpRyujinx.Controls.Add(this.btnLancerRyujinx);
            this.flpRyujinx.Controls.Add(this.btnManetteClavier);
            this.flpRyujinx.FlowDirection = System.Windows.Forms.FlowDirection.TopDown;
            this.flpRyujinx.Location = new System.Drawing.Point(9, 25);
            this.flpRyujinx.Name = "flpRyujinx";
            this.flpRyujinx.WrapContents = false;
            // 
            // grpDiagnostics
            // 
            this.grpDiagnostics.AutoSize = true;
            this.grpDiagnostics.AutoSizeMode = System.Windows.Forms.AutoSizeMode.GrowAndShrink;
            this.grpDiagnostics.Controls.Add(this.flpDiagnostics);
            this.grpDiagnostics.Margin = new System.Windows.Forms.Padding(6);
            this.grpDiagnostics.Name = "grpDiagnostics";
            this.grpDiagnostics.Padding = new System.Windows.Forms.Padding(6);
            this.grpDiagnostics.TabStop = false;
            this.grpDiagnostics.Text = "Diagnostics";
            // 
            // flpDiagnostics
            // 
            this.flpDiagnostics.AutoSize = true;
            this.flpDiagnostics.AutoSizeMode = System.Windows.Forms.AutoSizeMode.GrowAndShrink;
            this.flpDiagnostics.Controls.Add(this.btnDiagHurtbox);
            this.flpDiagnostics.Controls.Add(this.btnDiagHitbox);
            this.flpDiagnostics.Controls.Add(this.btnDiagProjectilesV16);
            this.flpDiagnostics.Controls.Add(this.btnDiagFrameData);
            this.flpDiagnostics.Controls.Add(this.btnDiagTechniques);
            this.flpDiagnostics.Controls.Add(this.btnDiagReadProjectiles);
            this.flpDiagnostics.Controls.Add(this.btnDiagScanProjectiles);
            this.flpDiagnostics.Controls.Add(this.btnDiagLiveMod);
            this.flpDiagnostics.Controls.Add(this.btnDiagLive);
            this.flpDiagnostics.Controls.Add(this.btnDiagMotionKind);
            this.flpDiagnostics.Controls.Add(this.btnDiagTestShieldMapping);
            this.flpDiagnostics.Controls.Add(this.btnDiagLogPositions);
            this.flpDiagnostics.Controls.Add(this.btnDiagFindAllCandidates);
            this.flpDiagnostics.FlowDirection = System.Windows.Forms.FlowDirection.TopDown;
            this.flpDiagnostics.Location = new System.Drawing.Point(9, 25);
            this.flpDiagnostics.Name = "flpDiagnostics";
            this.flpDiagnostics.WrapContents = false;
            // 
            // grpDonnees
            // 
            this.grpDonnees.AutoSize = true;
            this.grpDonnees.AutoSizeMode = System.Windows.Forms.AutoSizeMode.GrowAndShrink;
            this.grpDonnees.Controls.Add(this.flpDonnees);
            this.grpDonnees.Margin = new System.Windows.Forms.Padding(6);
            this.grpDonnees.Name = "grpDonnees";
            this.grpDonnees.Padding = new System.Windows.Forms.Padding(6);
            this.grpDonnees.TabStop = false;
            this.grpDonnees.Text = "Extraction et scraping";
            // 
            // flpDonnees
            // 
            this.flpDonnees.AutoSize = true;
            this.flpDonnees.AutoSizeMode = System.Windows.Forms.AutoSizeMode.GrowAndShrink;
            this.flpDonnees.Controls.Add(this.btnExtractAcmdHitboxes);
            this.flpDonnees.Controls.Add(this.btnExtractHurtboxes);
            this.flpDonnees.Controls.Add(this.btnExtractCharacterTraits);
            this.flpDonnees.Controls.Add(this.btnScrapeUltimateFrameData);
            this.flpDonnees.Controls.Add(this.btnSsbwikiScraper);
            this.flpDonnees.Controls.Add(this.btnScrapeSsbwikiTechniques);
            this.flpDonnees.Controls.Add(this.btnScrapeSmashtucesFr);
            this.flpDonnees.FlowDirection = System.Windows.Forms.FlowDirection.TopDown;
            this.flpDonnees.Location = new System.Drawing.Point(9, 25);
            this.flpDonnees.Name = "flpDonnees";
            this.flpDonnees.WrapContents = false;
            // 
            // btnMainPy
            // 
            this.btnMainPy.Name = "btnMainPy";
            this.btnMainPy.Size = new System.Drawing.Size(210, 30);
            this.btnMainPy.Text = "main.py";
            this.btnMainPy.UseVisualStyleBackColor = true;
            this.btnMainPy.Click += new System.EventHandler(this.btnMainPy_Click);
            // 
            // btnTrain
            // 
            this.btnTrain.Name = "btnTrain";
            this.btnTrain.Size = new System.Drawing.Size(210, 30);
            this.btnTrain.Text = "Entraînement PPO";
            this.btnTrain.UseVisualStyleBackColor = true;
            this.btnTrain.Click += new System.EventHandler(this.btnTrain_Click);
            // 
            // btnTrainImitation
            // 
            this.btnTrainImitation.Name = "btnTrainImitation";
            this.btnTrainImitation.Size = new System.Drawing.Size(210, 30);
            this.btnTrainImitation.Text = "Imitation (behavior cloning)";
            this.btnTrainImitation.UseVisualStyleBackColor = true;
            this.btnTrainImitation.Click += new System.EventHandler(this.btnTrainImitation_Click);
            // 
            // btnRecordHumanPlay
            // 
            this.btnRecordHumanPlay.Name = "btnRecordHumanPlay";
            this.btnRecordHumanPlay.Size = new System.Drawing.Size(210, 30);
            this.btnRecordHumanPlay.Text = "Enregistrer mes parties";
            this.btnRecordHumanPlay.UseVisualStyleBackColor = true;
            this.btnRecordHumanPlay.Click += new System.EventHandler(this.btnRecordHumanPlay_Click);
            // 
            // btnPreparerInstances
            // 
            this.btnPreparerInstances.Name = "btnPreparerInstances";
            this.btnPreparerInstances.Size = new System.Drawing.Size(210, 30);
            this.btnPreparerInstances.Text = "Préparer les instances";
            this.btnPreparerInstances.UseVisualStyleBackColor = true;
            this.btnPreparerInstances.Click += new System.EventHandler(this.btnPreparerInstances_Click);
            // 
            // btnLancerRyujinx
            // 
            this.btnLancerRyujinx.Name = "btnLancerRyujinx";
            this.btnLancerRyujinx.Size = new System.Drawing.Size(210, 30);
            this.btnLancerRyujinx.Text = "Lancer N Ryujinx";
            this.btnLancerRyujinx.UseVisualStyleBackColor = true;
            this.btnLancerRyujinx.Click += new System.EventHandler(this.btnLancerRyujinx_Click);
            // 
            // btnManetteClavier
            // 
            this.btnManetteClavier.Name = "btnManetteClavier";
            this.btnManetteClavier.Size = new System.Drawing.Size(210, 30);
            this.btnManetteClavier.Text = "Manette au clavier";
            this.btnManetteClavier.UseVisualStyleBackColor = true;
            this.btnManetteClavier.Click += new System.EventHandler(this.btnManetteClavier_Click);
            // 
            // btnDiagHurtbox
            // 
            this.btnDiagHurtbox.Name = "btnDiagHurtbox";
            this.btnDiagHurtbox.Size = new System.Drawing.Size(210, 30);
            this.btnDiagHurtbox.Text = "Hurtbox";
            this.btnDiagHurtbox.UseVisualStyleBackColor = true;
            this.btnDiagHurtbox.Click += new System.EventHandler(this.btnDiagHurtbox_Click);
            // 
            // btnDiagHitbox
            // 
            this.btnDiagHitbox.Name = "btnDiagHitbox";
            this.btnDiagHitbox.Size = new System.Drawing.Size(210, 30);
            this.btnDiagHitbox.Text = "Hitbox";
            this.btnDiagHitbox.UseVisualStyleBackColor = true;
            this.btnDiagHitbox.Click += new System.EventHandler(this.btnDiagHitbox_Click);
            // 
            // btnDiagProjectilesV16
            // 
            this.btnDiagProjectilesV16.Name = "btnDiagProjectilesV16";
            this.btnDiagProjectilesV16.Size = new System.Drawing.Size(210, 30);
            this.btnDiagProjectilesV16.Text = "Projectiles v16";
            this.btnDiagProjectilesV16.UseVisualStyleBackColor = true;
            this.btnDiagProjectilesV16.Click += new System.EventHandler(this.btnDiagProjectilesV16_Click);
            // 
            // btnDiagFrameData
            // 
            this.btnDiagFrameData.Name = "btnDiagFrameData";
            this.btnDiagFrameData.Size = new System.Drawing.Size(210, 30);
            this.btnDiagFrameData.Text = "Frame data v19";
            this.btnDiagFrameData.UseVisualStyleBackColor = true;
            this.btnDiagFrameData.Click += new System.EventHandler(this.btnDiagFrameData_Click);
            // 
            // btnDiagTechniques
            // 
            this.btnDiagTechniques.Name = "btnDiagTechniques";
            this.btnDiagTechniques.Size = new System.Drawing.Size(210, 30);
            this.btnDiagTechniques.Text = "Techniques (smashtuces)";
            this.btnDiagTechniques.UseVisualStyleBackColor = true;
            this.btnDiagTechniques.Click += new System.EventHandler(this.btnDiagTechniques_Click);
            // 
            // btnDiagReadProjectiles
            // 
            this.btnDiagReadProjectiles.Name = "btnDiagReadProjectiles";
            this.btnDiagReadProjectiles.Size = new System.Drawing.Size(210, 30);
            this.btnDiagReadProjectiles.Text = "Lecture des projectiles";
            this.btnDiagReadProjectiles.UseVisualStyleBackColor = true;
            this.btnDiagReadProjectiles.Click += new System.EventHandler(this.btnDiagReadProjectiles_Click);
            // 
            // btnDiagScanProjectiles
            // 
            this.btnDiagScanProjectiles.Name = "btnDiagScanProjectiles";
            this.btnDiagScanProjectiles.Size = new System.Drawing.Size(210, 30);
            this.btnDiagScanProjectiles.Text = "IDs des projectiles";
            this.btnDiagScanProjectiles.UseVisualStyleBackColor = true;
            this.btnDiagScanProjectiles.Click += new System.EventHandler(this.btnDiagScanProjectiles_Click);
            // 
            // btnDiagLiveMod
            // 
            this.btnDiagLiveMod.Name = "btnDiagLiveMod";
            this.btnDiagLiveMod.Size = new System.Drawing.Size(210, 30);
            this.btnDiagLiveMod.Text = "Live du mod";
            this.btnDiagLiveMod.UseVisualStyleBackColor = true;
            this.btnDiagLiveMod.Click += new System.EventHandler(this.btnDiagLiveMod_Click);
            // 
            // btnDiagLive
            // 
            this.btnDiagLive.Name = "btnDiagLive";
            this.btnDiagLive.Size = new System.Drawing.Size(210, 30);
            this.btnDiagLive.Text = "Live";
            this.btnDiagLive.UseVisualStyleBackColor = true;
            this.btnDiagLive.Click += new System.EventHandler(this.btnDiagLive_Click);
            // 
            // btnDiagMotionKind
            // 
            this.btnDiagMotionKind.Name = "btnDiagMotionKind";
            this.btnDiagMotionKind.Size = new System.Drawing.Size(210, 30);
            this.btnDiagMotionKind.Text = "Motion kind";
            this.btnDiagMotionKind.UseVisualStyleBackColor = true;
            this.btnDiagMotionKind.Click += new System.EventHandler(this.btnDiagMotionKind_Click);
            // 
            // btnDiagTestShieldMapping
            // 
            this.btnDiagTestShieldMapping.Name = "btnDiagTestShieldMapping";
            this.btnDiagTestShieldMapping.Size = new System.Drawing.Size(210, 30);
            this.btnDiagTestShieldMapping.Text = "Mapping du bouclier";
            this.btnDiagTestShieldMapping.UseVisualStyleBackColor = true;
            this.btnDiagTestShieldMapping.Click += new System.EventHandler(this.btnDiagTestShieldMapping_Click);
            // 
            // btnDiagLogPositions
            // 
            this.btnDiagLogPositions.Name = "btnDiagLogPositions";
            this.btnDiagLogPositions.Size = new System.Drawing.Size(210, 30);
            this.btnDiagLogPositions.Text = "Journal des positions";
            this.btnDiagLogPositions.UseVisualStyleBackColor = true;
            this.btnDiagLogPositions.Click += new System.EventHandler(this.btnDiagLogPositions_Click);
            // 
            // btnDiagFindAllCandidates
            // 
            this.btnDiagFindAllCandidates.Name = "btnDiagFindAllCandidates";
            this.btnDiagFindAllCandidates.Size = new System.Drawing.Size(210, 30);
            this.btnDiagFindAllCandidates.Text = "Copies du mod en mémoire";
            this.btnDiagFindAllCandidates.UseVisualStyleBackColor = true;
            this.btnDiagFindAllCandidates.Click += new System.EventHandler(this.btnDiagFindAllCandidates_Click);
            // 
            // btnExtractAcmdHitboxes
            // 
            this.btnExtractAcmdHitboxes.Name = "btnExtractAcmdHitboxes";
            this.btnExtractAcmdHitboxes.Size = new System.Drawing.Size(210, 30);
            this.btnExtractAcmdHitboxes.Text = "Hitbox ACMD";
            this.btnExtractAcmdHitboxes.UseVisualStyleBackColor = true;
            this.btnExtractAcmdHitboxes.Click += new System.EventHandler(this.btnExtractAcmdHitboxes_Click);
            // 
            // btnExtractHurtboxes
            // 
            this.btnExtractHurtboxes.Name = "btnExtractHurtboxes";
            this.btnExtractHurtboxes.Size = new System.Drawing.Size(210, 30);
            this.btnExtractHurtboxes.Text = "Hurtboxes (vl.prc)";
            this.btnExtractHurtboxes.UseVisualStyleBackColor = true;
            this.btnExtractHurtboxes.Click += new System.EventHandler(this.btnExtractHurtboxes_Click);
            // 
            // btnExtractCharacterTraits
            // 
            this.btnExtractCharacterTraits.Name = "btnExtractCharacterTraits";
            this.btnExtractCharacterTraits.Size = new System.Drawing.Size(210, 30);
            this.btnExtractCharacterTraits.Text = "Traits des persos";
            this.btnExtractCharacterTraits.UseVisualStyleBackColor = true;
            this.btnExtractCharacterTraits.Click += new System.EventHandler(this.btnExtractCharacterTraits_Click);
            // 
            // btnScrapeUltimateFrameData
            // 
            this.btnScrapeUltimateFrameData.Name = "btnScrapeUltimateFrameData";
            this.btnScrapeUltimateFrameData.Size = new System.Drawing.Size(210, 30);
            this.btnScrapeUltimateFrameData.Text = "Frame data";
            this.btnScrapeUltimateFrameData.UseVisualStyleBackColor = true;
            this.btnScrapeUltimateFrameData.Click += new System.EventHandler(this.btnScrapeUltimateFrameData_Click);
            // 
            // btnSsbwikiScraper
            // 
            this.btnSsbwikiScraper.Name = "btnSsbwikiScraper";
            this.btnSsbwikiScraper.Size = new System.Drawing.Size(210, 30);
            this.btnSsbwikiScraper.Text = "Notes ssbwiki";
            this.btnSsbwikiScraper.UseVisualStyleBackColor = true;
            this.btnSsbwikiScraper.Click += new System.EventHandler(this.btnSsbwikiScraper_Click);
            // 
            // btnScrapeSsbwikiTechniques
            // 
            this.btnScrapeSsbwikiTechniques.Name = "btnScrapeSsbwikiTechniques";
            this.btnScrapeSsbwikiTechniques.Size = new System.Drawing.Size(210, 30);
            this.btnScrapeSsbwikiTechniques.Text = "Techniques ssbwiki";
            this.btnScrapeSsbwikiTechniques.UseVisualStyleBackColor = true;
            this.btnScrapeSsbwikiTechniques.Click += new System.EventHandler(this.btnScrapeSsbwikiTechniques_Click);
            // 
            // btnScrapeSmashtucesFr
            // 
            this.btnScrapeSmashtucesFr.Name = "btnScrapeSmashtucesFr";
            this.btnScrapeSmashtucesFr.Size = new System.Drawing.Size(210, 30);
            this.btnScrapeSmashtucesFr.Text = "Smashtuces FR";
            this.btnScrapeSmashtucesFr.UseVisualStyleBackColor = true;
            this.btnScrapeSmashtucesFr.Click += new System.EventHandler(this.btnScrapeSmashtucesFr_Click);
            // 
            // tabConsoles
            // 
            this.tabConsoles.Dock = System.Windows.Forms.DockStyle.Fill;
            this.tabConsoles.Location = new System.Drawing.Point(0, 0);
            this.tabConsoles.Name = "tabConsoles";
            this.tabConsoles.SelectedIndex = 0;
            this.tabConsoles.Size = new System.Drawing.Size(1100, 320);
            this.tabConsoles.TabIndex = 0;
            // 
            // statusStrip
            // 
            this.statusStrip.Items.AddRange(new System.Windows.Forms.ToolStripItem[] { this.lblStatut });
            this.statusStrip.Location = new System.Drawing.Point(0, 858);
            this.statusStrip.Name = "statusStrip";
            this.statusStrip.Size = new System.Drawing.Size(1100, 22);
            this.statusStrip.TabIndex = 2;
            // 
            // lblStatut
            // 
            this.lblStatut.Name = "lblStatut";
            this.lblStatut.Text = "Prêt";
            // 
            // toolTip
            // 
            this.toolTip.SetToolTip(this.btnMainPy, "Menu principal : train / scan / eval / test / monitor");
            this.toolTip.SetToolTip(this.btnTrain, "ai/train.py --config");
            this.toolTip.SetToolTip(this.btnTrainImitation, "train_imitation.py");
            this.toolTip.SetToolTip(this.btnRecordHumanPlay, "record_human_play.py");
            this.toolTip.SetToolTip(this.btnPreparerInstances, "preparer_instances.bat N");
            this.toolTip.SetToolTip(this.btnLancerRyujinx, "lancer_ryujinx_instances.bat N");
            this.toolTip.SetToolTip(this.btnManetteClavier, "manette_clavier.py");
            this.toolTip.SetToolTip(this.btnDiagHurtbox, "diag_hurtbox.py [perso]");
            this.toolTip.SetToolTip(this.btnDiagHitbox, "diag_hitbox.py : hitbox dans les observations");
            this.toolTip.SetToolTip(this.btnDiagProjectilesV16, "diag_projectiles_v16.py : hitbox des projectiles + hitbox à venir");
            this.toolTip.SetToolTip(this.btnDiagFrameData, "diag_frame_data.py : frames avant d'agir, stun, avantage sur bouclier (mod v19)");
            this.toolTip.SetToolTip(this.btnDiagTechniques, "diag_techniques.py : détecteurs de config/technique_detectors.yaml en live (tu joues P1)");
            this.toolTip.SetToolTip(this.btnDiagReadProjectiles, "diag_read_projectiles.py : validation de read_projectiles()");
            this.toolTip.SetToolTip(this.btnDiagScanProjectiles, "diag_scan_projectiles.py : IDs de battle objects");
            this.toolTip.SetToolTip(this.btnDiagLiveMod, "diag_live_mod.py : diagnostic live du mod smash_rl_bridge");
            this.toolTip.SetToolTip(this.btnDiagLive, "diag_live.py : diagnostic live");
            this.toolTip.SetToolTip(this.btnDiagMotionKind, "diag_motion_kind.py : collecte hash40 -> coup réel");
            this.toolTip.SetToolTip(this.btnDiagTestShieldMapping, "diag_test_shield_mapping.py : L / ZL / R");
            this.toolTip.SetToolTip(this.btnDiagLogPositions, "diag_log_positions.py : position en continu dans un CSV");
            this.toolTip.SetToolTip(this.btnDiagFindAllCandidates, "diag_find_all_candidates.py : toutes les occurrences de magic+version");
            this.toolTip.SetToolTip(this.btnExtractAcmdHitboxes, "extract_acmd_hitboxes.py");
            this.toolTip.SetToolTip(this.btnExtractHurtboxes, "extract_hurtboxes.py");
            this.toolTip.SetToolTip(this.btnExtractCharacterTraits, "extract_character_traits.py");
            this.toolTip.SetToolTip(this.btnScrapeUltimateFrameData, "scrape_ultimate_frame_data.py");
            this.toolTip.SetToolTip(this.btnSsbwikiScraper, "ssbwiki_scraper.py");
            this.toolTip.SetToolTip(this.btnScrapeSsbwikiTechniques, "scrape_ssbwiki_techniques.py");
            this.toolTip.SetToolTip(this.btnScrapeSmashtucesFr, "scrape_smashtuces_fr.py");
            // 
            // FSmashRL
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(7F, 15F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.ClientSize = new System.Drawing.Size(1100, 880);
            this.Controls.Add(this.splitPrincipal);
            this.Controls.Add(this.statusStrip);
            this.Controls.Add(this.menuStrip);
            this.MainMenuStrip = this.menuStrip;
            this.MinimumSize = new System.Drawing.Size(700, 500);
            this.Name = "FSmashRL";
            this.StartPosition = System.Windows.Forms.FormStartPosition.CenterScreen;
            this.Text = "FSmashRL";
            this.FormClosing += new System.Windows.Forms.FormClosingEventHandler(this.FSmashRL_FormClosing);
            this.Load += new System.EventHandler(this.FSmashRL_Load);
            this.flpCommandes.ResumeLayout(false);
            this.flpCommandes.PerformLayout();
            this.splitPrincipal.Panel1.ResumeLayout(false);
            this.splitPrincipal.Panel2.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.splitPrincipal)).EndInit();
            this.splitPrincipal.ResumeLayout(false);
            this.menuStrip.ResumeLayout(false);
            this.menuStrip.PerformLayout();
            this.statusStrip.ResumeLayout(false);
            this.statusStrip.PerformLayout();
            this.ResumeLayout(false);
            this.PerformLayout();

        }

        #endregion

        private System.Windows.Forms.MenuStrip menuStrip;
        private System.Windows.Forms.ToolStripMenuItem mnuFichier;
        private System.Windows.Forms.ToolStripMenuItem mnuOuvrirDossier;
        private System.Windows.Forms.ToolStripMenuItem mnuParametres;
        private System.Windows.Forms.ToolStripSeparator toolStripSeparator1;
        private System.Windows.Forms.ToolStripMenuItem mnuQuitter;
        private System.Windows.Forms.ToolStripMenuItem mnuAffichage;
        private System.Windows.Forms.ToolStripMenuItem mnuAfficherConsoles;
        private System.Windows.Forms.ToolStripMenuItem mnuConsolesSeparees;
        private System.Windows.Forms.ToolStripMenuItem mnuToutRattacher;
        private System.Windows.Forms.ToolStripSeparator toolStripSeparator2;
        private System.Windows.Forms.ToolStripMenuItem mnuFermerTerminees;
        private System.Windows.Forms.ToolStripMenuItem mnuScripts;
        private System.Windows.Forms.ToolStripMenuItem mnuConsoleExterne;
        private System.Windows.Forms.ToolStripMenuItem mnuArreterTout;
        private System.Windows.Forms.SplitContainer splitPrincipal;
        private System.Windows.Forms.FlowLayoutPanel flpCommandes;
        private System.Windows.Forms.TabControl tabConsoles;
        private System.Windows.Forms.ToolTip toolTip;
        private System.Windows.Forms.StatusStrip statusStrip;
        private System.Windows.Forms.ToolStripStatusLabel lblStatut;
        private System.Windows.Forms.GroupBox grpEntrainement;
        private System.Windows.Forms.FlowLayoutPanel flpEntrainement;
        private System.Windows.Forms.Button btnMainPy;
        private System.Windows.Forms.Button btnTrain;
        private System.Windows.Forms.Button btnTrainImitation;
        private System.Windows.Forms.Button btnRecordHumanPlay;
        private System.Windows.Forms.GroupBox grpRyujinx;
        private System.Windows.Forms.FlowLayoutPanel flpRyujinx;
        private System.Windows.Forms.Button btnPreparerInstances;
        private System.Windows.Forms.Button btnLancerRyujinx;
        private System.Windows.Forms.Button btnManetteClavier;
        private System.Windows.Forms.GroupBox grpDiagnostics;
        private System.Windows.Forms.FlowLayoutPanel flpDiagnostics;
        private System.Windows.Forms.Button btnDiagHurtbox;
        private System.Windows.Forms.Button btnDiagHitbox;
        private System.Windows.Forms.Button btnDiagProjectilesV16;
        private System.Windows.Forms.Button btnDiagFrameData;
        private System.Windows.Forms.Button btnDiagTechniques;
        private System.Windows.Forms.Button btnDiagReadProjectiles;
        private System.Windows.Forms.Button btnDiagScanProjectiles;
        private System.Windows.Forms.Button btnDiagLiveMod;
        private System.Windows.Forms.Button btnDiagLive;
        private System.Windows.Forms.Button btnDiagMotionKind;
        private System.Windows.Forms.Button btnDiagTestShieldMapping;
        private System.Windows.Forms.Button btnDiagLogPositions;
        private System.Windows.Forms.Button btnDiagFindAllCandidates;
        private System.Windows.Forms.GroupBox grpDonnees;
        private System.Windows.Forms.FlowLayoutPanel flpDonnees;
        private System.Windows.Forms.Button btnExtractAcmdHitboxes;
        private System.Windows.Forms.Button btnExtractHurtboxes;
        private System.Windows.Forms.Button btnExtractCharacterTraits;
        private System.Windows.Forms.Button btnScrapeUltimateFrameData;
        private System.Windows.Forms.Button btnSsbwikiScraper;
        private System.Windows.Forms.Button btnScrapeSsbwikiTechniques;
        private System.Windows.Forms.Button btnScrapeSmashtucesFr;
    }
}
