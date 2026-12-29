namespace calice_concreto
{
    using System;
    using System.ComponentModel;
    using System.Drawing;
    using System.Windows.Forms;

    public class frmSobre : Form
    {
        private IContainer components = null;
        private Label label1;
        private Button button1;

        public frmSobre()
        {
            this.InitializeComponent();
        }

        private void button1_Click(object sender, EventArgs e)
        {
            base.Close();
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing && (this.components != null))
            {
                this.components.Dispose();
            }
            base.Dispose(disposing);
        }

        private void InitializeComponent()
        {
            ComponentResourceManager manager = new ComponentResourceManager(typeof(frmSobre));
            this.label1 = new Label();
            this.button1 = new Button();
            base.SuspendLayout();
            this.label1.Location = new Point(12, 9);
            this.label1.Name = "label1";
            this.label1.Size = new Size(0x182, 170);
            this.label1.TabIndex = 0;
            this.label1.Text = manager.GetString("label1.Text");
            this.label1.Click += new EventHandler(this.label1_Click);
            this.button1.Location = new Point(0x8d, 0xad);
            this.button1.Name = "button1";
            this.button1.Size = new Size(0x66, 30);
            this.button1.TabIndex = 1;
            this.button1.Text = "OK";
            this.button1.UseVisualStyleBackColor = true;
            this.button1.Click += new EventHandler(this.button1_Click);
            base.AutoScaleDimensions = new SizeF(6f, 13f);
            base.AutoScaleMode = AutoScaleMode.Font;
            base.ClientSize = new Size(0x191, 0xe0);
            base.Controls.Add(this.button1);
            base.Controls.Add(this.label1);
            base.Icon = (Icon) manager.GetObject("$this.Icon");
            base.MaximizeBox = false;
            base.MinimizeBox = false;
            base.Name = "frmSobre";
            base.StartPosition = FormStartPosition.CenterScreen;
            this.Text = "Sobre";
            base.ResumeLayout(false);
        }

        private void label1_Click(object sender, EventArgs e)
        {
        }
    }
}

