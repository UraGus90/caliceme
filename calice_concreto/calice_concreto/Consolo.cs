namespace calice_concreto
{
    using System;
    using System.Windows.Forms;

    public class Consolo
    {
        private double _a;
        private double _ddash;
        private double _b;
        private double _n;
        private double _c;
        private double _h;
        private double _fck;
        private double _fyk;
        private double _Fk;
        private double _d;
        private double _Hk;
        private double _fi;
        private int _fase;
        private bool f;
        private double _As_tir;
        private double _As_v;
        private double _As_cos;
        private double _As_transv;
        private double _As_tir_min;
        private double _Armadura_tirante_final;

        public void CalcularArmaduraCurto()
        {
            double num = this.Ddash * (this.Forca_Horizontal / this.Forca);
            double num2 = ((this.Comprimento_Consolo - ((this.Cobrimento + (this.Bitola_Tirante / 10.0)) + 2.0)) - this.Distancia_a) - num;
            double num3 = num2 + num;
            double num5 = Math.Atan(this.Altura_Util_Consolo / (num3 + this.Distancia_a)) * 57.295779513082323;
            if ((((this.Forca / Math.Sin(num5 * 0.017453292519943295)) / (((2.0 * num2) * Math.Sin(num5 * 0.017453292519943295)) * this.Largura_Consolo)) * 10.0) > (this.Resistencia_Concreto / 1.4))
            {
                MessageBox.Show("Tens\x00e3o solicitante maior que a resistente! Redimensionar! ", "AVISO", MessageBoxButtons.OK, MessageBoxIcon.Exclamation);
            }
            else
            {
                this.Armadura_sv = (0.1 + (this.Distancia_a / this.Altura_Util_Consolo)) * ((10.0 * this.Forca) / this.Escoamento_Aco);
                this.Armadura_Tirante = this.Armadura_sv + ((10.0 * this.Forca_Horizontal) / this.Escoamento_Aco);
                this.Armadura_Final_Tirante = (this.Armadura_Tirante <= this.Armadura_Tirante_Min) ? this.Armadura_Tirante_Min : this.Armadura_Tirante;
                this.Armadura_costura = (this.Armadura_sv < this.Armadura_Tirante_Min) ? (0.26666666666666666 * this.Armadura_Tirante_Min) : (0.26666666666666666 * this.Armadura_sv);
                this.Armadura_Transversal = (0.0015 * this.Altura_Consolo) * this.Largura_Consolo;
            }
        }

        public void CalcularArmaduraMuitoCurto()
        {
            double num5 = 0.0;
            double num = 10.0 * (this.Forca / (this.Largura_Consolo * this.Altura_Consolo));
            double num6 = !this.VerificarFase() ? 1.0 : 1.4;
            this.Armadura_sv = 8.0 * (this.Forca / (this.Escoamento_Aco * num6));
            this.Armadura_Tirante = this.Armadura_sv + ((10.0 * this.Forca_Horizontal) / this.Escoamento_Aco);
            double num2 = 3.0 + ((0.9 * (this.Armadura_Tirante / (this.Largura_Consolo * this.Altura_Util_Consolo))) * this.Escoamento_Aco);
            double num4 = 8.0;
            if (num2 > ((0.27 * (1.0 - (this.Resistencia_Concreto / 250.0))) * (this.Resistencia_Concreto / 1.4)))
            {
                MessageBox.Show("Aumentar a resist\x00eancia do concreto ou redimensionar!", "AVISO", MessageBoxButtons.OK, MessageBoxIcon.Exclamation);
            }
            else
            {
                num5 = (num2 >= num4) ? num4 : num2;
                if (num >= num5)
                {
                    MessageBox.Show("Redimensionar a c\x00e1lice ou aumentar resist\x00eancia do concreto!", "AVISO", MessageBoxButtons.OK, MessageBoxIcon.Exclamation);
                }
                else
                {
                    this.Armadura_Final_Tirante = (this.Armadura_Tirante <= this.Armadura_Tirante_Min) ? this.Armadura_Tirante_Min : this.Armadura_Tirante;
                    double num8 = (0.33333333333333331 * this.Armadura_sv) + (((0.0015 * this.Largura_Consolo) * 0.0) * this.Altura_Util_Consolo);
                    double num9 = (0.0015 * this.Largura_Consolo) * this.Altura_Util_Consolo;
                    if (num8 > num9)
                    {
                        this.Armadura_costura = num8;
                    }
                    else if (num9 > num8)
                    {
                        this.Armadura_costura = num9;
                    }
                    this.Armadura_Transversal = (0.0015 * this.Altura_Consolo) * this.Largura_Consolo;
                }
            }
        }

        public void VerificarConsolo()
        {
            double num = this.Distancia_a / this.Altura_Util_Consolo;
            if (num >= 1.0)
            {
                MessageBox.Show("N\x00e3o \x00e9 considerado consolo! Dimensionar conforme NBR 6118.", "AVISO", MessageBoxButtons.OK, MessageBoxIcon.Exclamation);
            }
            else if ((num < 1.0) && (num > 0.5))
            {
                MessageBox.Show("C\x00e1lculo como consolo curto!", "AVISO", MessageBoxButtons.OK, MessageBoxIcon.Asterisk);
                this.CalcularArmaduraCurto();
            }
            else if (num <= 0.5)
            {
                MessageBox.Show("C\x00e1lculo como consolo muito curto!", "AVISO", MessageBoxButtons.OK, MessageBoxIcon.Asterisk);
                this.CalcularArmaduraMuitoCurto();
            }
        }

        public bool VerificarFase()
        {
            if (this.Fase == 1)
            {
                this.f = true;
            }
            else if (this.Fase == 2)
            {
                this.f = false;
            }
            return this.f;
        }

        public double Distancia_a
        {
            get
            {
                return this._a;
            }
            set
            {
                this._a = value;
            }
        }

        public double Ddash
        {
            get
            {
                return this._ddash;
            }
            set
            {
                this._ddash = value;
            }
        }

        public double Largura_Consolo
        {
            get
            {
                return this._b;
            }
            set
            {
                this._b = value;
            }
        }

        public double Comprimento_Consolo
        {
            get
            {
                return this._n;
            }
            set
            {
                this._n = value;
            }
        }

        public double Altura_Consolo
        {
            get
            {
                return this._h;
            }
            set
            {
                this._h = value;
            }
        }

        public double Cobrimento
        {
            get
            {
                return this._c;
            }
            set
            {
                this._c = value;
            }
        }

        public double Altura_Util_Consolo
        {
            get
            {
                return (this._d = this._h - this._ddash);
            }
            set
            {
                this._d = value;
            }
        }

        public double Resistencia_Concreto
        {
            get
            {
                return this._fck;
            }
            set
            {
                this._fck = value;
            }
        }

        public double Escoamento_Aco
        {
            get
            {
                return this._fyk;
            }
            set
            {
                this._fyk = value;
            }
        }

        public double Forca
        {
            get
            {
                return this._Fk;
            }
            set
            {
                this._Fk = value;
            }
        }

        private double Forca_Horizontal
        {
            get
            {
                return (this._Hk = 0.8 * this._Fk);
            }
            set
            {
                this._Hk = value;
            }
        }

        public double Bitola_Tirante
        {
            get
            {
                return this._fi;
            }
            set
            {
                this._fi = value;
            }
        }

        private double Armadura_Tirante
        {
            get
            {
                return this._As_tir;
            }
            set
            {
                this._As_tir = value;
            }
        }

        private double Armadura_sv
        {
            get
            {
                return this._As_v;
            }
            set
            {
                this._As_v = value;
            }
        }

        public double Armadura_costura
        {
            get
            {
                return this._As_cos;
            }
            set
            {
                this._As_cos = value;
            }
        }

        public double Armadura_Transversal
        {
            get
            {
                return this._As_transv;
            }
            set
            {
                this._As_transv = value;
            }
        }

        private double Armadura_Tirante_Min
        {
            get
            {
                return (this._As_tir_min = ((0.04 * this.Largura_Consolo) * this.Altura_Util_Consolo) * (this.Resistencia_Concreto / (this.Escoamento_Aco * 1.15)));
            }
            set
            {
                this._As_tir_min = value;
            }
        }

        public double Armadura_Final_Tirante
        {
            get
            {
                return this._Armadura_tirante_final;
            }
            set
            {
                this._Armadura_tirante_final = value;
            }
        }

        public int Fase
        {
            get
            {
                return this._fase;
            }
            set
            {
                this._fase = value;
            }
        }
    }
}

