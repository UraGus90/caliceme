namespace calice_concreto
{
    using System;
    using System.Collections.Generic;
    using System.ComponentModel;
    using System.Drawing;
    using System.Runtime.CompilerServices;
    using System.Windows.Forms;

    public class frmConfiguracoes : Form
    {
        private IContainer components = null;
        private Button button1;
        private Button button2;
        private Label label1;
        private ComboBox combo_fck;
        private Label label2;
        private ComboBox combo_aco;
        private Label label4;
        private ComboBox combo_fase;
        private Label label3;
        private Label label5;
        private TextBox text_min_concreto;
        private TextBox text_min_aco;
        private Label label6;
        private Label label7;
        private ComboBox combo_bitola;
        private Label label8;
        private ComboBox combo_tipo_calice;
        private ComboBox combo_classe_ambiental;
        private Label label9;

        public frmConfiguracoes()
        {
            this.InitializeComponent();
            this.text_min_aco.Text = "1,15";
            this.text_min_concreto.Text = "1,4";
        }

        private void button1_Click(object sender, EventArgs e)
        {
            this.Fck = double.Parse(this.combo_fck.Text);
            if (this.combo_aco.Text != "CA-50")
            {
                if (this.combo_aco.Text != "CA-60")
                {
                    MessageBox.Show("Falta inser\x00e7\x00e3o de dados!", "ERRO", MessageBoxButtons.OK, MessageBoxIcon.Hand);
                    return;
                }
                else
                {
                    this.Aco = 600.0;
                }
            }
            else
            {
                this.Aco = 500.0;
            }
            if (this.combo_fase.Text != "1")
            {
                if (this.combo_fase.Text != "2")
                {
                    MessageBox.Show("Falta inser\x00e7\x00e3o de dados!", "ERRO", MessageBoxButtons.OK, MessageBoxIcon.Hand);
                    return;
                }
                else
                {
                    this.Gama_n = 1.2;
                }
            }
            else
            {
                this.Gama_n = 1.1;
            }
            this.Tipo_Fase = int.Parse(this.combo_fase.Text);
            if ((this.text_min_aco.Text == "") || (this.text_min_concreto.Text == ""))
            {
                MessageBox.Show("Falta inser\x00e7\x00e3o de dados!", "ERRO", MessageBoxButtons.OK, MessageBoxIcon.Hand);
            }
            else
            {
                this.Gama_c = double.Parse(this.text_min_concreto.Text);
                this.Gama_s = double.Parse(this.text_min_aco.Text);
                this.Bitola = double.Parse(this.combo_bitola.Text);
                this.Tipo_Calice = this.combo_tipo_calice.Text;
                if ((this.combo_classe_ambiental.Text != "CA-I") && (this.combo_classe_ambiental.Text != "CA-II"))
                {
                    if (this.combo_classe_ambiental.Text != "CA-III")
                    {
                        if (this.combo_classe_ambiental.Text != "CA-IV")
                        {
                            MessageBox.Show("Falta inser\x00e7\x00e3o de dados!", "ERRO", MessageBoxButtons.OK, MessageBoxIcon.Hand);
                            return;
                        }
                        else
                        {
                            this.Cobrimento_calice = 5.0;
                        }
                    }
                    else
                    {
                        this.Cobrimento_calice = 4.0;
                    }
                }
                else
                {
                    this.Cobrimento_calice = 3.0;
                }
                base.Close();
            }
        }

        private void button2_Click(object sender, EventArgs e)
        {
            this.Fck = 0.0;
            this.Aco = 0.0;
            this.Gama_n = 0.0;
            this.Gama_c = 0.0;
            this.Gama_s = 0.0;
            this.Bitola = 0.0;
            this.Tipo_Calice = null;
            this.Cobrimento_calice = 0.0;
            base.Close();
        }

        private void combo_aco_SelectedIndexChanged(object sender, EventArgs e)
        {
        }

        private void combo_bitola_SelectedIndexChanged(object sender, EventArgs e)
        {
        }

        private void combo_classe_ambiental_SelectedIndexChanged(object sender, EventArgs e)
        {
        }

        private void combo_fase_SelectedIndexChanged(object sender, EventArgs e)
        {
        }

        private void combo_fck_Click(object sender, EventArgs e)
        {
        }

        private void combo_tipo_calice_SelectedIndexChanged(object sender, EventArgs e)
        {
        }

        private void comboBox1_SelectedIndexChanged(object sender, EventArgs e)
        {
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing && (this.components != null))
            {
                this.components.Dispose();
            }
            base.Dispose(disposing);
        }

        private void frmConfiguracoes_Load(object sender, EventArgs e)
        {
            List<double> list1 = new List<double>();
            list1.Add(25.0);
            list1.Add(30.0);
            list1.Add(35.0);
            list1.Add(40.0);
            list1.Add(45.0);
            list1.Add(50.0);
            list1.Add(55.0);
            list1.Add(60.0);
            list1.Add(70.0);
            list1.Add(80.0);
            list1.Add(90.0);
            foreach (double num in list1)
            {
                this.combo_fck.Items.Add(num);
            }
            string item = "CA-50";
            string str2 = "CA-60";
            this.combo_aco.Items.Add(item);
            this.combo_aco.Items.Add(str2);
            this.combo_fase.Items.Add(1);
            this.combo_fase.Items.Add(2);
            List<string> list4 = new List<string>();
            list4.Add("8,0");
            list4.Add("10,0");
            list4.Add("12,5");
            list4.Add("16,0");
            list4.Add("20,0");
            list4.Add("25,0");
            list4.Add("32,0");
            foreach (string str3 in list4)
            {
                this.combo_bitola.Items.Add(str3);
            }
            this.combo_tipo_calice.Items.Add("Lisa");
            this.combo_tipo_calice.Items.Add("Rugosa");
            List<string> list5 = new List<string>();
            list5.Add("CA-I");
            list5.Add("CA-II");
            list5.Add("CA-III");
            list5.Add("CA-IV");
            foreach (string str4 in list5)
            {
                this.combo_classe_ambiental.Items.Add(str4);
            }
        }

        private void InitializeComponent()
        {
            ComponentResourceManager manager = new ComponentResourceManager(typeof(frmConfiguracoes));
            this.button1 = new Button();
            this.button2 = new Button();
            this.label1 = new Label();
            this.combo_fck = new ComboBox();
            this.label2 = new Label();
            this.combo_aco = new ComboBox();
            this.label4 = new Label();
            this.combo_fase = new ComboBox();
            this.label3 = new Label();
            this.label5 = new Label();
            this.text_min_concreto = new TextBox();
            this.text_min_aco = new TextBox();
            this.label6 = new Label();
            this.label7 = new Label();
            this.combo_bitola = new ComboBox();
            this.label8 = new Label();
            this.combo_tipo_calice = new ComboBox();
            this.combo_classe_ambiental = new ComboBox();
            this.label9 = new Label();
            base.SuspendLayout();
            this.button1.Location = new Point(15, 0x159);
            this.button1.Name = "button1";
            this.button1.Size = new Size(0x6a, 0x26);
            this.button1.TabIndex = 0;
            this.button1.Text = "OK";
            this.button1.UseVisualStyleBackColor = true;
            this.button1.Click += new EventHandler(this.button1_Click);
            this.button2.Location = new Point(140, 0x159);
            this.button2.Name = "button2";
            this.button2.Size = new Size(0x6a, 0x26);
            this.button2.TabIndex = 1;
            this.button2.Text = "Cancelar";
            this.button2.UseVisualStyleBackColor = true;
            this.button2.Click += new EventHandler(this.button2_Click);
            this.label1.AutoSize = true;
            this.label1.Location = new Point(12, 13);
            this.label1.Name = "label1";
            this.label1.Size = new Size(0x7a, 13);
            this.label1.TabIndex = 2;
            this.label1.Text = "Resist\x00eancia do concreto";
            this.combo_fck.DropDownStyle = ComboBoxStyle.DropDownList;
            this.combo_fck.FormattingEnabled = true;
            this.combo_fck.Location = new Point(140, 10);
            this.combo_fck.Name = "combo_fck";
            this.combo_fck.Size = new Size(0x37, 0x15);
            this.combo_fck.TabIndex = 3;
            this.combo_fck.SelectedIndexChanged += new EventHandler(this.comboBox1_SelectedIndexChanged);
            this.combo_fck.Click += new EventHandler(this.combo_fck_Click);
            this.label2.AutoSize = true;
            this.label2.Location = new Point(0xc9, 13);
            this.label2.Name = "label2";
            this.label2.Size = new Size(0x1d, 13);
            this.label2.TabIndex = 4;
            this.label2.Text = "MPa";
            this.combo_aco.DropDownStyle = ComboBoxStyle.DropDownList;
            this.combo_aco.FormattingEnabled = true;
            this.combo_aco.Location = new Point(140, 0x37);
            this.combo_aco.Name = "combo_aco";
            this.combo_aco.Size = new Size(90, 0x15);
            this.combo_aco.TabIndex = 6;
            this.combo_aco.SelectedIndexChanged += new EventHandler(this.combo_aco_SelectedIndexChanged);
            this.label4.AutoSize = true;
            this.label4.Location = new Point(12, 0x3a);
            this.label4.Name = "label4";
            this.label4.Size = new Size(0x40, 13);
            this.label4.TabIndex = 5;
            this.label4.Text = "Tipo de a\x00e7o";
            this.combo_fase.DropDownStyle = ComboBoxStyle.DropDownList;
            this.combo_fase.FormattingEnabled = true;
            this.combo_fase.Location = new Point(140, 0x89);
            this.combo_fase.Name = "combo_fase";
            this.combo_fase.Size = new Size(0x37, 0x15);
            this.combo_fase.TabIndex = 8;
            this.combo_fase.SelectedIndexChanged += new EventHandler(this.combo_fase_SelectedIndexChanged);
            this.label3.AutoSize = true;
            this.label3.Location = new Point(12, 140);
            this.label3.Name = "label3";
            this.label3.Size = new Size(0x65, 13);
            this.label3.TabIndex = 7;
            this.label3.Text = "Fase de constru\x00e7\x00e3o";
            this.label5.AutoSize = true;
            this.label5.Location = new Point(12, 230);
            this.label5.Name = "label5";
            this.label5.Size = new Size(100, 13);
            this.label5.TabIndex = 9;
            this.label5.Text = "Coef. min. Concreto";
            this.text_min_concreto.Location = new Point(140, 0xe3);
            this.text_min_concreto.Name = "text_min_concreto";
            this.text_min_concreto.Size = new Size(0x25, 20);
            this.text_min_concreto.TabIndex = 10;
            this.text_min_aco.Location = new Point(140, 0x10c);
            this.text_min_aco.Name = "text_min_aco";
            this.text_min_aco.Size = new Size(0x25, 20);
            this.text_min_aco.TabIndex = 12;
            this.label6.AutoSize = true;
            this.label6.Location = new Point(12, 0x113);
            this.label6.Name = "label6";
            this.label6.Size = new Size(0x4c, 13);
            this.label6.TabIndex = 11;
            this.label6.Text = "Coef. min. A\x00e7o";
            this.label7.AutoSize = true;
            this.label7.Location = new Point(12, 0xb9);
            this.label7.Name = "label7";
            this.label7.Size = new Size(80, 13);
            this.label7.TabIndex = 13;
            this.label7.Text = "Bitola do tirante";
            this.combo_bitola.DropDownStyle = ComboBoxStyle.DropDownList;
            this.combo_bitola.FormattingEnabled = true;
            this.combo_bitola.Location = new Point(140, 0xb6);
            this.combo_bitola.Name = "combo_bitola";
            this.combo_bitola.Size = new Size(0x37, 0x15);
            this.combo_bitola.TabIndex = 14;
            this.combo_bitola.SelectedIndexChanged += new EventHandler(this.combo_bitola_SelectedIndexChanged);
            this.label8.AutoSize = true;
            this.label8.Location = new Point(12, 310);
            this.label8.Name = "label8";
            this.label8.Size = new Size(0x5f, 13);
            this.label8.TabIndex = 15;
            this.label8.Text = "Interface da c\x00e1lice";
            this.combo_tipo_calice.DropDownStyle = ComboBoxStyle.DropDownList;
            this.combo_tipo_calice.FormattingEnabled = true;
            this.combo_tipo_calice.Location = new Point(140, 0x133);
            this.combo_tipo_calice.Name = "combo_tipo_calice";
            this.combo_tipo_calice.Size = new Size(90, 0x15);
            this.combo_tipo_calice.TabIndex = 0x10;
            this.combo_tipo_calice.SelectedIndexChanged += new EventHandler(this.combo_tipo_calice_SelectedIndexChanged);
            this.combo_classe_ambiental.DropDownStyle = ComboBoxStyle.DropDownList;
            this.combo_classe_ambiental.FormattingEnabled = true;
            this.combo_classe_ambiental.Location = new Point(140, 0x62);
            this.combo_classe_ambiental.Name = "combo_classe_ambiental";
            this.combo_classe_ambiental.Size = new Size(90, 0x15);
            this.combo_classe_ambiental.TabIndex = 0x12;
            this.combo_classe_ambiental.SelectedIndexChanged += new EventHandler(this.combo_classe_ambiental_SelectedIndexChanged);
            this.label9.AutoSize = true;
            this.label9.Location = new Point(12, 0x65);
            this.label9.Name = "label9";
            this.label9.Size = new Size(0x79, 13);
            this.label9.TabIndex = 0x11;
            this.label9.Text = "Classe de agressividade";
            base.AutoScaleDimensions = new SizeF(6f, 13f);
            base.AutoScaleMode = AutoScaleMode.Font;
            base.ClientSize = new Size(0x110, 0x18b);
            base.Controls.Add(this.combo_classe_ambiental);
            base.Controls.Add(this.label9);
            base.Controls.Add(this.combo_tipo_calice);
            base.Controls.Add(this.label8);
            base.Controls.Add(this.combo_bitola);
            base.Controls.Add(this.label7);
            base.Controls.Add(this.text_min_aco);
            base.Controls.Add(this.label6);
            base.Controls.Add(this.text_min_concreto);
            base.Controls.Add(this.label5);
            base.Controls.Add(this.combo_fase);
            base.Controls.Add(this.label3);
            base.Controls.Add(this.combo_aco);
            base.Controls.Add(this.label4);
            base.Controls.Add(this.label2);
            base.Controls.Add(this.combo_fck);
            base.Controls.Add(this.label1);
            base.Controls.Add(this.button2);
            base.Controls.Add(this.button1);
            base.Icon = (Icon) manager.GetObject("$this.Icon");
            base.Name = "frmConfiguracoes";
            this.RightToLeft = RightToLeft.No;
            this.Text = "Configura\x00e7\x00f5es";
            base.Load += new EventHandler(this.frmConfiguracoes_Load);
            base.ResumeLayout(false);
            base.PerformLayout();
        }

        public double Fck { get; set; }

        public double Aco { get; set; }

        public double Gama_n { get; set; }

        public int Tipo_Fase { get; set; }

        public double Gama_c { get; set; }

        public double Gama_s { get; set; }

        public double Bitola { get; set; }

        public string Tipo_Calice { get; set; }

        public double Cobrimento_calice { get; set; }
    }
}

