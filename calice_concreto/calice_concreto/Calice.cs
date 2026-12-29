namespace calice_concreto
{
    using System;
    using System.Runtime.CompilerServices;
    using System.Windows.Forms;

    internal class Calice : Consolo
    {
        public double _momento;
        public double _carga_axial;
        public double _carga_transversal;
        public double _altura_pilar;
        public double _k;
        public double _l_emb;
        public double _cal_a;
        public double _e_nb;
        public double _coef_atrito;
        public double _hsfd;
        public double _nbd;
        public double _folga;
        public double _colarinho;
        public double _altura_calice;
        public double _comprimento_calice;
        public double _armadura_secund_col;
        public double _armadura_horiz_principal;
        public double _armadura_horiz_secundaria;
        public double _largura_calice;

        public void CalcularCalice()
        {
            if (this.K <= 0.15)
            {
                this.L_emb = 1.5 * (0.01 * this.Altura_Pilar);
            }
            else
            {
                this.L_emb = (this.K < 2.0) ? (((0.01 * this.Altura_Pilar) / 1.85) * ((0.5 * this.K) + 2.7)) : (2.0 * (0.01 * this.Altura_Pilar));
            }
            if (this.K <= 0.15)
            {
                this.D_a = this.L_emb / 6.0;
            }
            else
            {
                this.D_a = (this.K < 2.0) ? (this.L_emb * (0.172 - (0.036 * this.K))) : (this.L_emb / 10.0);
            }
            if (this.K <= 0.15)
            {
                this.E_nb = 0.0;
            }
            else
            {
                this.E_nb = (this.K < 2.0) ? (((0.01 * this.Altura_Pilar) / 1.85) * ((0.25 * this.K) - 0.0375)) : (0.25 * (0.01 * this.Altura_Pilar));
            }
            if (this.Tipo_calice == "Lisa")
            {
                if (this.K <= 0.15)
                {
                    this.Coef_Atrito = 0.0;
                }
                else
                {
                    this.Coef_Atrito = (this.K < 2.0) ? (0.16216216216216217 * (this.K - 0.15)) : 0.3;
                }
            }
            else if (this.Tipo_calice == "Rugosa")
            {
                if (this.K <= 0.15)
                {
                    this.Coef_Atrito = 0.3;
                }
                else
                {
                    this.Coef_Atrito = (this.K < 2.0) ? (0.027027027027027029 * ((6.0 * this.K) + 10.2)) : 0.6;
                }
            }
            double num = ((0.1 * this.L_emb) - ((0.75 * this.Coef_Atrito) * (this.Altura_Pilar * 0.01))) / (1.0 + Math.Pow(this.Coef_Atrito, 2.0));
            this.H_sfd = (((1.4 * this.Momento) - ((1.4 * this.Carga_Axial) * ((0.0025 * this.Altura_Pilar) + (this.Coef_Atrito * num)))) + ((1.4 * this.Carga_Transversal) * (this.L_emb - num))) / ((0.8 * this.L_emb) + ((this.Coef_Atrito * 0.01) * this.Altura_Pilar));
            this.N_bd = ((1.4 * this.Carga_Axial) - ((this.Coef_Atrito * 1.4) * this.Carga_Transversal)) / (1.0 + Math.Pow(this.Coef_Atrito, 2.0));
            this.As_vss = (5.0 * this.N_bd) / base.Escoamento_Aco;
            if ((0.001 * (this.H_sfd / (((0.2 * this.L_emb) * 0.01) * this.Altura_Pilar))) > ((0.4 * base.Resistencia_Concreto) / 1.4))
            {
                MessageBox.Show("Aumentar a resistência do concreto, armadura horizontal principal (As,hp) n\x00e3o calculada!", "AVISO!", MessageBoxButtons.OK, MessageBoxIcon.Exclamation);
            }
            else
            {
                MessageBox.Show("OK! Verificada a tensão de contato!", "AVISO!", MessageBoxButtons.OK, MessageBoxIcon.Asterisk);
                this.As_hp = (10.0 * this.H_sfd) / (2.0 * base.Escoamento_Aco);
            }
        }

        public double Momento
        {
            get
            {
                return this._momento;
            }
            set
            {
                this._momento = value;
            }
        }

        public double Carga_Axial
        {
            get
            {
                return this._carga_axial;
            }
            set
            {
                this._carga_axial = value;
            }
        }

        public double Carga_Transversal
        {
            get
            {
                return this._carga_transversal;
            }
            set
            {
                this._carga_transversal = value;
            }
        }

        public double Altura_Pilar
        {
            get
            {
                return this._altura_pilar;
            }
            set
            {
                this._altura_pilar = value;
            }
        }

        public double K
        {
            get
            {
                return (this._k = this._momento / ((this._carga_axial * 0.01) * this._altura_pilar));
            }
            set
            {
                this._k = value;
            }
        }

        public double L_emb
        {
            get
            {
                return this._l_emb;
            }
            set
            {
                this._l_emb = value;
            }
        }

        public double D_a
        {
            get
            {
                return this._cal_a;
            }
            set
            {
                this._cal_a = value;
            }
        }

        public double E_nb
        {
            get
            {
                return this._e_nb;
            }
            set
            {
                this._e_nb = value;
            }
        }

        public double Coef_Atrito
        {
            get
            {
                return this._coef_atrito;
            }
            set
            {
                this._coef_atrito = value;
            }
        }

        public string Tipo_calice { get; set; }

        public double H_sfd
        {
            get
            {
                return this._hsfd;
            }
            set
            {
                this._hsfd = value;
            }
        }

        public double N_bd
        {
            get
            {
                return this._nbd;
            }
            set
            {
                this._nbd = value;
            }
        }

        public double Folga
        {
            get
            {
                return this._folga;
            }
            set
            {
                this._folga = value;
            }
        }

        public double Colarinho
        {
            get
            {
                return this._colarinho;
            }
            set
            {
                this._colarinho = value;
            }
        }

        public double Altura_Calice
        {
            get
            {
                return this._altura_calice;
            }
            set
            {
                this._altura_calice = value;
            }
        }

        public double Comprimento_Calice
        {
            get
            {
                return this._comprimento_calice;
            }
            set
            {
                this._comprimento_calice = value;
            }
        }

        public double Largura_Calice
        {
            get
            {
                return this._largura_calice;
            }
            set
            {
                this._largura_calice = value;
            }
        }

        public double As_vss
        {
            get
            {
                return this._armadura_secund_col;
            }
            set
            {
                this._armadura_secund_col = value;
            }
        }

        public double As_hp
        {
            get
            {
                return this._armadura_horiz_principal;
            }
            set
            {
                this._armadura_horiz_principal = value;
            }
        }

        public double As_hs
        {
            get
            {
                return (this._armadura_horiz_secundaria = (0.0015 * this._altura_calice) * this._largura_calice);
            }
            set
            {
                this._armadura_horiz_secundaria = value;
            }
        }
    }
}

