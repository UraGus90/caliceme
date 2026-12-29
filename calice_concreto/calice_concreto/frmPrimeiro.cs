namespace calice_concreto
{
    using System;
    using System.Collections.Generic;
    using System.ComponentModel;
    using System.Diagnostics;
    using System.Drawing;
    using System.IO;
    using System.Runtime.CompilerServices;
    using System.Text;
    using System.Windows.Forms;

    public class frmPrimeiro : Form
    {
        private IContainer components = null;
        private TextBox text_altura_pilar;
        private TextBox text_comprimento_calice;
        private TextBox text_folga;
        private Label label1;
        private Label label2;
        private Label label3;
        private GroupBox groupBox1;
        private Label label5;
        private TextBox text_axial;
        private Label label4;
        private TextBox text_momento;
        private Label label6;
        private Button button2;
        private MenuStrip menu_principal;
        private ToolStripMenuItem mnu_arquivo;
        private ToolStripMenuItem sairToolStripMenuItem;
        private ToolStripMenuItem mnu_projeto;
        private ToolStripMenuItem mnu_projeto_config;
        private ToolStripMenuItem mnu_ajuda;
        private ToolStripMenuItem mnu_ajuda_sobre;
        private GroupBox groupBox2;
        private Label label7;
        private Label label8;
        private Label label9;
        private Label label10;
        private Label label12;
        private TextBox text_transversal;
        private Label label14;
        private Label label13;
        private Label label11;
        private Label label15;
        private TextBox text_colarinho;
        private Label label20;
        private Label label19;
        private Label label18;
        private Label label21;
        private TextBox text_ddash;
        private Label label22;
        private PictureBox pictureBox1;
        private PictureBox pictureBox2;

        public frmPrimeiro()
        {
            this.InitializeComponent();
        }

        private void button1_Click(object sender, EventArgs e)
        {
        }

        private void button2_Click(object sender, EventArgs e)
        {
            int num1;
            if (((this.fck == 0.0) || ((this.aco == 0.0) || ((this.fase == 0) || (this.bitola == 0.0)))) || (this.tipo_calice == null))
            {
                num1 = 1;
            }
            else
            {
                num1 = (int) (this.cobrimento == 0.0);
            }
            if (num1 != 0)
            {
                MessageBox.Show("Os dados n\x00e3o foram completados! V\x00e1 para Projetos --> Configura\x00e7\x00f5es", "ATEN\x00c7\x00c3O", MessageBoxButtons.OK, MessageBoxIcon.Exclamation);
            }
            else
            {
                int num14;
                if (((this.text_altura_pilar.Text == "") || ((this.text_colarinho.Text == "") || ((this.text_folga.Text == "") || ((this.text_folga.Text == "") || ((this.text_comprimento_calice.Text == "") || ((this.text_momento.Text == "") || (this.text_axial.Text == ""))))))) || (this.text_transversal.Text == ""))
                {
                    num14 = 1;
                }
                else
                {
                    num14 = (int) (this.text_ddash.Text == "");
                }
                if (num14 != 0)
                {
                    MessageBox.Show("Insira todos os dados na caixa de texto!", "ERRO", MessageBoxButtons.OK, MessageBoxIcon.Hand);
                }
                else
                {
                    Calice calice = new Calice {
                        Momento = double.Parse(this.text_momento.Text),
                        Carga_Axial = double.Parse(this.text_axial.Text),
                        Carga_Transversal = double.Parse(this.text_transversal.Text),
                        Altura_Pilar = double.Parse(this.text_altura_pilar.Text),
                        Colarinho = double.Parse(this.text_colarinho.Text),
                        Folga = double.Parse(this.text_folga.Text)
                    };
                    calice.Altura_Calice = ((2.0 * calice.Folga) + calice.Altura_Pilar) + (2.0 * calice.Colarinho);
                    calice.Comprimento_Calice = double.Parse(this.text_comprimento_calice.Text);
                    calice.Largura_Calice = double.Parse(this.text_colarinho.Text);
                    calice.Tipo_calice = this.tipo_calice;
                    calice.Resistencia_Concreto = this.fck;
                    calice.Escoamento_Aco = this.aco / this.gama_s;
                    calice.CalcularCalice();
                    calice.Forca = (this.gama_n * calice.H_sfd) / 2.0;
                    calice.Distancia_a = calice.Comprimento_Calice - (100.0 * calice.D_a);
                    calice.Altura_Consolo = calice.Altura_Calice;
                    calice.Comprimento_Consolo = calice.Comprimento_Calice;
                    calice.Largura_Consolo = calice.Largura_Calice;
                    calice.Cobrimento = this.cobrimento;
                    calice.Ddash = double.Parse(this.text_ddash.Text);
                    calice.Bitola_Tirante = this.bitola;
                    calice.Fase = this.fase;
                    calice.VerificarConsolo();
                    string folderPath = Environment.GetFolderPath(Environment.SpecialFolder.Personal);
                    string str2 = @"\relatorio.rtf";
                    MessageBox.Show("O relat\x00f3rio ser\x00e1 salvo na pasta: " + folderPath, "AVISO", MessageBoxButtons.OK, MessageBoxIcon.Asterisk);
                    StreamWriter writer = new StreamWriter(folderPath + str2, false, Encoding.UTF8);
                    writer.WriteLine("## CaliceMe vers\x00e3o 0.1 ##");
                    writer.WriteLine("C\x00e1lculo de c\x00e1lice de interface lisa e rugosa segundo a NBR 9062/17");
                    writer.WriteLine("#######################################################");
                    writer.WriteLine("PAR\x00c2METROS ADOTADOS");
                    writer.WriteLine("## Geometria ##");
                    writer.WriteLine("Interface: " + this.tipo_calice);
                    writer.WriteLine("Folga: " + calice.Folga + " cm");
                    writer.WriteLine("Colarinho: " + calice.Colarinho + " cm");
                    writer.WriteLine("Pilar: " + calice.Altura_Pilar + " cm");
                    writer.WriteLine("Altura da c\x00e1lice: " + calice.Altura_Calice + " cm");
                    writer.WriteLine("Largura da c\x00e1lice: " + calice.Largura_Calice + " cm");
                    writer.WriteLine("Comprimento da c\x00e1lice: " + calice.Comprimento_Calice + " cm");
                    writer.WriteLine("d': " + calice.Ddash + " cm");
                    writer.WriteLine("## Carregamentos ##");
                    writer.WriteLine("Momento: " + calice.Momento + " kNm");
                    writer.WriteLine("Carga Axial: " + calice.Carga_Axial + " kN");
                    writer.WriteLine("Carga Transversal: " + calice.Carga_Transversal + " kN");
                    writer.WriteLine("## Material##");
                    writer.WriteLine("Escoamento do a\x00e7o: " + this.aco + " MPa");
                    writer.WriteLine("Concreto --> Fck: " + calice.Resistencia_Concreto);
                    writer.WriteLine("Cobrimento: " + calice.Cobrimento + " cm");
                    writer.WriteLine("##################");
                    writer.WriteLine("RESULTADOS");
                    writer.WriteLine("Comprimento de embutimento: " + Math.Round((double) (100.0 * calice.L_emb), 2) + " cm");
                    writer.WriteLine("Excentricidade (enb): " + Math.Round((double) (100.0 * calice.E_nb), 2) + " cm");
                    writer.WriteLine("Coeficiente de atrito: " + Math.Round(calice.Coef_Atrito, 3));
                    writer.WriteLine("Hsfd: " + Math.Round(calice.H_sfd, 2) + " kN");
                    writer.WriteLine("Nbd: " + Math.Round(calice.N_bd, 2) + " kN");
                    writer.WriteLine("##################");
                    writer.WriteLine("RESUMO DAS ARMADURAS");
                    writer.WriteLine("Armadura vertical principal (As,vp): " + Math.Round(calice.Armadura_Final_Tirante, 2) + " cm\x00b2");
                    List<double> list1 = new List<double>();
                    list1.Add(8.0);
                    list1.Add(10.0);
                    list1.Add(12.5);
                    list1.Add(16.0);
                    list1.Add(20.0);
                    list1.Add(25.0);
                    list1.Add(32.0);
                    List<double> list = list1;
                    foreach (double num2 in list)
                    {
                        double num3 = 0.78539816339744828 * Math.Pow(num2 / 10.0, 2.0);
                        double a = calice.Armadura_Final_Tirante / num3;
                        writer.WriteLine(Math.Ceiling(a) + " \x00d8 " + num2);
                    }
                    double num = (calice.As_vss / 4.0) + calice.Armadura_costura;
                    writer.WriteLine("Armadura vertical secund\x00e1ria (As,vs) : " + Math.Round(num, 2) + " cm\x00b2");
                    foreach (double num5 in list)
                    {
                        double num6 = 0.78539816339744828 * Math.Pow(num5 / 10.0, 2.0);
                        double a = num / num6;
                        writer.WriteLine(Math.Ceiling(a) + " \x00d8 " + num5);
                    }
                    writer.WriteLine("A armadura horizontal principal (As,hp):  " + Math.Round(calice.As_hp, 2) + " cm\x00b2");
                    foreach (double num8 in list)
                    {
                        double num9 = 0.78539816339744828 * Math.Pow(num8 / 10.0, 2.0);
                        double a = calice.As_hp / num9;
                        writer.WriteLine(Math.Ceiling(a) + " \x00d8 " + num8);
                    }
                    writer.WriteLine("A armadura horizontal secund\x00e1ria (As,hs):  " + Math.Round(calice.As_hs, 2) + " cm\x00b2");
                    foreach (double num11 in list)
                    {
                        double num12 = 0.78539816339744828 * Math.Pow(num11 / 10.0, 2.0);
                        double a = calice.As_hs / num12;
                        writer.WriteLine(Math.Ceiling(a) + " \x00d8 " + num11);
                    }
                    Process.Start("wordpad", folderPath + str2);
                    writer.Dispose();
                }
            }
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing && (this.components != null))
            {
                this.components.Dispose();
            }
            base.Dispose(disposing);
        }

        private void groupBox2_Enter(object sender, EventArgs e)
        {
        }

        private void InitializeComponent()
        {
            ComponentResourceManager manager = new ComponentResourceManager(typeof(frmPrimeiro));
            this.text_altura_pilar = new TextBox();
            this.text_comprimento_calice = new TextBox();
            this.text_folga = new TextBox();
            this.label1 = new Label();
            this.label2 = new Label();
            this.label3 = new Label();
            this.groupBox1 = new GroupBox();
            this.label20 = new Label();
            this.label19 = new Label();
            this.label18 = new Label();
            this.label12 = new Label();
            this.text_transversal = new TextBox();
            this.label5 = new Label();
            this.text_axial = new TextBox();
            this.label4 = new Label();
            this.text_momento = new TextBox();
            this.label6 = new Label();
            this.button2 = new Button();
            this.menu_principal = new MenuStrip();
            this.mnu_arquivo = new ToolStripMenuItem();
            this.sairToolStripMenuItem = new ToolStripMenuItem();
            this.mnu_projeto = new ToolStripMenuItem();
            this.mnu_projeto_config = new ToolStripMenuItem();
            this.mnu_ajuda = new ToolStripMenuItem();
            this.mnu_ajuda_sobre = new ToolStripMenuItem();
            this.groupBox2 = new GroupBox();
            this.label21 = new Label();
            this.text_ddash = new TextBox();
            this.label22 = new Label();
            this.label15 = new Label();
            this.text_colarinho = new TextBox();
            this.label14 = new Label();
            this.label13 = new Label();
            this.label11 = new Label();
            this.label10 = new Label();
            this.label9 = new Label();
            this.label8 = new Label();
            this.label7 = new Label();
            this.pictureBox1 = new PictureBox();
            this.pictureBox2 = new PictureBox();
            this.groupBox1.SuspendLayout();
            this.menu_principal.SuspendLayout();
            this.groupBox2.SuspendLayout();
            ((ISupportInitialize) this.pictureBox1).BeginInit();
            ((ISupportInitialize) this.pictureBox2).BeginInit();
            base.SuspendLayout();
            this.text_altura_pilar.Location = new Point(6, 0x3d);
            this.text_altura_pilar.Name = "text_altura_pilar";
            this.text_altura_pilar.Size = new Size(0x29, 20);
            this.text_altura_pilar.TabIndex = 2;
            this.text_comprimento_calice.Location = new Point(6, 0x6a);
            this.text_comprimento_calice.Name = "text_comprimento_calice";
            this.text_comprimento_calice.Size = new Size(0x29, 20);
            this.text_comprimento_calice.TabIndex = 3;
            this.text_folga.Location = new Point(6, 0x93);
            this.text_folga.Name = "text_folga";
            this.text_folga.Size = new Size(0x29, 20);
            this.text_folga.TabIndex = 4;
            this.label1.AutoSize = true;
            this.label1.Location = new Point(3, 0x2a);
            this.label1.Name = "label1";
            this.label1.Size = new Size(0x5f, 13);
            this.label1.TabIndex = 6;
            this.label1.Text = "Altura do pilar  (hp)";
            this.label2.AutoSize = true;
            this.label2.Location = new Point(3, 0x57);
            this.label2.Name = "label2";
            this.label2.Size = new Size(0x72, 13);
            this.label2.TabIndex = 7;
            this.label2.Text = "Comprimento c\x00e1lice (L)";
            this.label3.AutoSize = true;
            this.label3.Location = new Point(3, 0x81);
            this.label3.Name = "label3";
            this.label3.Size = new Size(100, 13);
            this.label3.TabIndex = 8;
            this.label3.Text = "Folga para o pilar (f)";
            this.groupBox1.Controls.Add(this.label20);
            this.groupBox1.Controls.Add(this.label19);
            this.groupBox1.Controls.Add(this.label18);
            this.groupBox1.Controls.Add(this.label12);
            this.groupBox1.Controls.Add(this.text_transversal);
            this.groupBox1.Controls.Add(this.label5);
            this.groupBox1.Controls.Add(this.text_axial);
            this.groupBox1.Controls.Add(this.label4);
            this.groupBox1.Controls.Add(this.text_momento);
            this.groupBox1.Location = new Point(0x1bf, 40);
            this.groupBox1.Name = "groupBox1";
            this.groupBox1.Size = new Size(0x62, 0xae);
            this.groupBox1.TabIndex = 10;
            this.groupBox1.TabStop = false;
            this.groupBox1.Text = "Cargas";
            this.label20.AutoSize = true;
            this.label20.Location = new Point(0x3f, 0x92);
            this.label20.Name = "label20";
            this.label20.Size = new Size(0x15, 13);
            this.label20.TabIndex = 0x13;
            this.label20.Text = "kN";
            this.label19.AutoSize = true;
            this.label19.Location = new Point(0x3f, 0x5e);
            this.label19.Name = "label19";
            this.label19.Size = new Size(0x15, 13);
            this.label19.TabIndex = 0x12;
            this.label19.Text = "kN";
            this.label18.AutoSize = true;
            this.label18.Location = new Point(0x3d, 40);
            this.label18.Name = "label18";
            this.label18.Size = new Size(0x1d, 13);
            this.label18.TabIndex = 0x11;
            this.label18.Text = "kNm";
            this.label12.AutoSize = true;
            this.label12.Location = new Point(0x11, 0x79);
            this.label12.Name = "label12";
            this.label12.Size = new Size(20, 13);
            this.label12.TabIndex = 0x10;
            this.label12.Text = "Vk";
            this.label12.Click += new EventHandler(this.label12_Click);
            this.text_transversal.Location = new Point(0x10, 0x8b);
            this.text_transversal.Name = "text_transversal";
            this.text_transversal.Size = new Size(0x29, 20);
            this.text_transversal.TabIndex = 15;
            this.text_transversal.TextChanged += new EventHandler(this.textBox7_TextChanged);
            this.label5.AutoSize = true;
            this.label5.Location = new Point(0x10, 0x47);
            this.label5.Name = "label5";
            this.label5.Size = new Size(0x15, 13);
            this.label5.TabIndex = 14;
            this.label5.Text = "Nk";
            this.text_axial.Location = new Point(0x10, 0x57);
            this.text_axial.Name = "text_axial";
            this.text_axial.Size = new Size(0x29, 20);
            this.text_axial.TabIndex = 13;
            this.label4.AutoSize = true;
            this.label4.Location = new Point(0x10, 0x15);
            this.label4.Name = "label4";
            this.label4.Size = new Size(0x16, 13);
            this.label4.TabIndex = 12;
            this.label4.Text = "Mk";
            this.text_momento.Location = new Point(0x10, 0x25);
            this.text_momento.Name = "text_momento";
            this.text_momento.Size = new Size(0x29, 20);
            this.text_momento.TabIndex = 11;
            this.label6.AutoSize = true;
            this.label6.Location = new Point(3, 0xae);
            this.label6.Name = "label6";
            this.label6.Size = new Size(0x43, 13);
            this.label6.TabIndex = 12;
            this.label6.Text = "Colarinho (C)";
            this.button2.Location = new Point(0x1d3, 0x119);
            this.button2.Name = "button2";
            this.button2.Size = new Size(0x80, 0x29);
            this.button2.TabIndex = 15;
            this.button2.Text = "CALCULAR ";
            this.button2.UseVisualStyleBackColor = true;
            this.button2.Click += new EventHandler(this.button2_Click);
            ToolStripItem[] toolStripItems = new ToolStripItem[] { this.mnu_arquivo, this.mnu_projeto, this.mnu_ajuda };
            this.menu_principal.Items.AddRange(toolStripItems);
            this.menu_principal.Location = new Point(0, 0);
            this.menu_principal.Name = "menu_principal";
            this.menu_principal.Size = new Size(0x27b, 0x18);
            this.menu_principal.TabIndex = 0x10;
            this.menu_principal.Text = "menuStrip1";
            ToolStripItem[] itemArray2 = new ToolStripItem[] { this.sairToolStripMenuItem };
            this.mnu_arquivo.DropDownItems.AddRange(itemArray2);
            this.mnu_arquivo.Name = "mnu_arquivo";
            this.mnu_arquivo.Size = new Size(0x3d, 20);
            this.mnu_arquivo.Text = "Arquivo";
            this.sairToolStripMenuItem.Name = "sairToolStripMenuItem";
            this.sairToolStripMenuItem.Size = new Size(0x5d, 0x16);
            this.sairToolStripMenuItem.Text = "Sair";
            this.sairToolStripMenuItem.Click += new EventHandler(this.sairToolStripMenuItem_Click);
            ToolStripItem[] itemArray3 = new ToolStripItem[] { this.mnu_projeto_config };
            this.mnu_projeto.DropDownItems.AddRange(itemArray3);
            this.mnu_projeto.Name = "mnu_projeto";
            this.mnu_projeto.Size = new Size(0x39, 20);
            this.mnu_projeto.Text = "Projeto";
            this.mnu_projeto.Click += new EventHandler(this.mnu_projeto_Click);
            this.mnu_projeto_config.Name = "mnu_projeto_config";
            this.mnu_projeto_config.Size = new Size(0x97, 0x16);
            this.mnu_projeto_config.Text = "Configura\x00e7\x00f5es";
            this.mnu_projeto_config.Click += new EventHandler(this.mnu_projeto_config_Click);
            ToolStripItem[] itemArray4 = new ToolStripItem[] { this.mnu_ajuda_sobre };
            this.mnu_ajuda.DropDownItems.AddRange(itemArray4);
            this.mnu_ajuda.Name = "mnu_ajuda";
            this.mnu_ajuda.Size = new Size(50, 20);
            this.mnu_ajuda.Text = "Ajuda";
            this.mnu_ajuda_sobre.Name = "mnu_ajuda_sobre";
            this.mnu_ajuda_sobre.Size = new Size(0x71, 0x16);
            this.mnu_ajuda_sobre.Text = "Sobre...";
            this.mnu_ajuda_sobre.Click += new EventHandler(this.mnu_ajuda_sobre_Click);
            this.groupBox2.Controls.Add(this.label21);
            this.groupBox2.Controls.Add(this.text_ddash);
            this.groupBox2.Controls.Add(this.label22);
            this.groupBox2.Controls.Add(this.label15);
            this.groupBox2.Controls.Add(this.text_colarinho);
            this.groupBox2.Controls.Add(this.label14);
            this.groupBox2.Controls.Add(this.label13);
            this.groupBox2.Controls.Add(this.label6);
            this.groupBox2.Controls.Add(this.label11);
            this.groupBox2.Controls.Add(this.label10);
            this.groupBox2.Controls.Add(this.label9);
            this.groupBox2.Controls.Add(this.label8);
            this.groupBox2.Controls.Add(this.text_folga);
            this.groupBox2.Controls.Add(this.label3);
            this.groupBox2.Controls.Add(this.label7);
            this.groupBox2.Controls.Add(this.label1);
            this.groupBox2.Controls.Add(this.label2);
            this.groupBox2.Controls.Add(this.text_comprimento_calice);
            this.groupBox2.Controls.Add(this.text_altura_pilar);
            this.groupBox2.Location = new Point(0x105, 40);
            this.groupBox2.Name = "groupBox2";
            this.groupBox2.Size = new Size(0xa7, 0x130);
            this.groupBox2.TabIndex = 15;
            this.groupBox2.TabStop = false;
            this.groupBox2.Text = "Par\x00e2metros da c\x00e1lice";
            this.groupBox2.Enter += new EventHandler(this.groupBox2_Enter);
            this.label21.AutoSize = true;
            this.label21.Location = new Point(0x35, 0xf4);
            this.label21.Name = "label21";
            this.label21.Size = new Size(0x15, 13);
            this.label21.TabIndex = 20;
            this.label21.Text = "cm";
            this.text_ddash.Location = new Point(6, 0xf1);
            this.text_ddash.Name = "text_ddash";
            this.text_ddash.Size = new Size(0x29, 20);
            this.text_ddash.TabIndex = 0x13;
            this.label22.AutoSize = true;
            this.label22.Location = new Point(3, 0xe1);
            this.label22.Name = "label22";
            this.label22.Size = new Size(0x41, 13);
            this.label22.TabIndex = 0x12;
            this.label22.Text = "Dist\x00e2ncia d' ";
            this.label15.AutoSize = true;
            this.label15.Location = new Point(0x35, 0xc1);
            this.label15.Name = "label15";
            this.label15.Size = new Size(0x15, 13);
            this.label15.TabIndex = 14;
            this.label15.Text = "cm";
            this.text_colarinho.Location = new Point(6, 190);
            this.text_colarinho.Name = "text_colarinho";
            this.text_colarinho.Size = new Size(0x29, 20);
            this.text_colarinho.TabIndex = 13;
            this.label14.AutoSize = true;
            this.label14.Location = new Point(0x35, 150);
            this.label14.Name = "label14";
            this.label14.Size = new Size(0x15, 13);
            this.label14.TabIndex = 9;
            this.label14.Text = "cm";
            this.label13.AutoSize = true;
            this.label13.Location = new Point(0x35, 0x6d);
            this.label13.Name = "label13";
            this.label13.Size = new Size(0x15, 13);
            this.label13.TabIndex = 8;
            this.label13.Text = "cm";
            this.label11.AutoSize = true;
            this.label11.Location = new Point(0x35, 0x40);
            this.label11.Name = "label11";
            this.label11.Size = new Size(0x15, 13);
            this.label11.TabIndex = 7;
            this.label11.Text = "cm";
            this.label10.AutoSize = true;
            this.label10.Location = new Point(3, 0x4e);
            this.label10.Name = "label10";
            this.label10.Size = new Size(0, 13);
            this.label10.TabIndex = 3;
            this.label9.AutoSize = true;
            this.label9.Location = new Point(3, 0x65);
            this.label9.Name = "label9";
            this.label9.Size = new Size(0, 13);
            this.label9.TabIndex = 2;
            this.label8.AutoSize = true;
            this.label8.Location = new Point(3, 0x37);
            this.label8.Name = "label8";
            this.label8.Size = new Size(0, 13);
            this.label8.TabIndex = 1;
            this.label7.AutoSize = true;
            this.label7.Location = new Point(3, 0x20);
            this.label7.Name = "label7";
            this.label7.Size = new Size(0, 13);
            this.label7.TabIndex = 0;
            this.pictureBox1.Image = (Image) manager.GetObject("pictureBox1.Image");
            this.pictureBox1.Location = new Point(12, 40);
            this.pictureBox1.Name = "pictureBox1";
            this.pictureBox1.Size = new Size(0xc7, 0xa7);
            this.pictureBox1.SizeMode = PictureBoxSizeMode.StretchImage;
            this.pictureBox1.TabIndex = 0x15;
            this.pictureBox1.TabStop = false;
            this.pictureBox2.Image = (Image) manager.GetObject("pictureBox2.Image");
            this.pictureBox2.Location = new Point(12, 0xd5);
            this.pictureBox2.Name = "pictureBox2";
            this.pictureBox2.Size = new Size(0xc7, 0x7a);
            this.pictureBox2.SizeMode = PictureBoxSizeMode.StretchImage;
            this.pictureBox2.TabIndex = 0x16;
            this.pictureBox2.TabStop = false;
            base.AutoScaleDimensions = new SizeF(6f, 13f);
            base.AutoScaleMode = AutoScaleMode.Font;
            base.ClientSize = new Size(0x27b, 0x160);
            base.ControlBox = false;
            base.Controls.Add(this.pictureBox2);
            base.Controls.Add(this.pictureBox1);
            base.Controls.Add(this.groupBox2);
            base.Controls.Add(this.button2);
            base.Controls.Add(this.groupBox1);
            base.Controls.Add(this.menu_principal);
            base.FormBorderStyle = FormBorderStyle.SizableToolWindow;
            base.Icon = (Icon) manager.GetObject("$this.Icon");
            base.MainMenuStrip = this.menu_principal;
            base.MaximizeBox = false;
            base.MinimizeBox = false;
            base.Name = "frmPrimeiro";
            base.StartPosition = FormStartPosition.CenterScreen;
            this.Text = "CaliceMe";
            this.groupBox1.ResumeLayout(false);
            this.groupBox1.PerformLayout();
            this.menu_principal.ResumeLayout(false);
            this.menu_principal.PerformLayout();
            this.groupBox2.ResumeLayout(false);
            this.groupBox2.PerformLayout();
            ((ISupportInitialize) this.pictureBox1).EndInit();
            ((ISupportInitialize) this.pictureBox2).EndInit();
            base.ResumeLayout(false);
            base.PerformLayout();
        }

        private void label12_Click(object sender, EventArgs e)
        {
        }

        private void mnu_ajuda_sobre_Click(object sender, EventArgs e)
        {
            new frmSobre().ShowDialog();
        }

        private void mnu_projeto_Click(object sender, EventArgs e)
        {
        }

        private void mnu_projeto_config_Click(object sender, EventArgs e)
        {
            int num1;
            frmConfiguracoes configuracoes = new frmConfiguracoes();
            configuracoes.ShowDialog();
            if (((configuracoes.Fck <= 0.0) || ((configuracoes.Aco <= 0.0) || ((configuracoes.Gama_n == 0.0) || (configuracoes.Bitola == 0.0)))) || (configuracoes.Tipo_Calice == null))
            {
                num1 = 0;
            }
            else
            {
                num1 = (int) !(configuracoes.Cobrimento_calice == 0.0);
            }
            if (num1 == 0)
            {
                MessageBox.Show("Insira os dados em Projeto --> Configura\x00e7\x00f5es! ", "AVISO!", MessageBoxButtons.OK, MessageBoxIcon.Exclamation);
            }
            else
            {
                this.fck = configuracoes.Fck;
                this.aco = configuracoes.Aco;
                this.gama_n = configuracoes.Gama_n;
                this.fase = configuracoes.Tipo_Fase;
                this.gama_c = configuracoes.Gama_c;
                this.gama_s = configuracoes.Gama_s;
                this.bitola = configuracoes.Bitola;
                this.tipo_calice = configuracoes.Tipo_Calice;
                this.cobrimento = configuracoes.Cobrimento_calice;
            }
        }

        private void sairToolStripMenuItem_Click(object sender, EventArgs e)
        {
            Application.Exit();
        }

        private void textBox7_TextChanged(object sender, EventArgs e)
        {
        }

        public double fck { get; set; }

        public double aco { get; set; }

        public int fase { get; set; }

        public double gama_n { get; set; }

        public double gama_c { get; set; }

        public double gama_s { get; set; }

        public double bitola { get; set; }

        public string tipo_calice { get; set; }

        public double cobrimento { get; set; }
    }
}

