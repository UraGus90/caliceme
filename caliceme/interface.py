"""Janelas do CaliceMe em tkinter, no arranjo do programa original."""

from __future__ import annotations

import os
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from caliceme import __version__
from caliceme.calculo import (
    ACOS, BITOLAS, COBRIMENTOS, FCKS, GAMA_N, LISA, RUGOSA,
    Configuracao, DadosInvalidos, Entrada, calcular,
)
from caliceme.relatorio import gerar_texto, numero, salvar

RECURSOS = Path(__file__).parent / "recursos"

SOBRE = f"""Programa para fins acadêmicos desenvolvido por Gustavo Guimarães Cruz

Cálculo de armadura de cálice pré-moldado de interface lisa e rugosa
Versão {__version__}

Os resultados, bem como a utilização do programa, são de total \
responsabilidade do usuário

Em caso de bugs ou dúvidas de utilização, entre em contato:
ggcengc@gmail.com"""

MARCAS_CRITICAS = (
    "ATENÇÃO", "NÃO CALCULADA", "Redimensionar", "Aumentar", "Não é considerado",
)

GEOMETRIA = (
    ("altura_pilar", "Altura do pilar (hp)"),
    ("comprimento", "Comprimento do cálice (L)"),
    ("folga", "Folga para o pilar (f)"),
    ("colarinho", "Colarinho (C)"),
    ("d_linha", "Distância d'"),
)
CARGAS = (
    ("momento", "Mk", "kNm"),
    ("axial", "Nk", "kN"),
    ("transversal", "Vk", "kN"),
)


def ler_numero(texto: str) -> float:
    """Aceita vírgula ou ponto como separador decimal."""
    return float(texto.strip().replace(",", "."))


def aplicar_icone(janela: tk.Misc) -> None:
    try:
        janela.iconbitmap(str(RECURSOS / "caliceme.ico"))
    except tk.TclError:
        pass  # .ico só é aceito no Windows


class JanelaConfiguracoes(tk.Toplevel):
    def __init__(self, pai: tk.Misc, valores: dict[str, str]):
        super().__init__(pai)
        self.title("Configurações")
        self.resizable(False, False)
        self.transient(pai)
        aplicar_icone(self)
        self.configuracao: Configuracao | None = None
        self.valores = {
            chave: tk.StringVar(self, valores.get(chave, padrao))
            for chave, padrao in (
                ("fck", ""), ("aco", ""), ("classe", ""), ("fase", ""),
                ("bitola", ""), ("gama_c", "1,4"), ("gama_s", "1,15"),
                ("interface", ""),
            )
        }
        campos = (
            ("fck", "Resistência do concreto (MPa)", [str(v) for v in FCKS]),
            ("aco", "Tipo de aço", list(ACOS)),
            ("classe", "Classe de agressividade", list(COBRIMENTOS)),
            ("fase", "Fases de construção", [str(v) for v in GAMA_N]),
            ("bitola", "Bitola do tirante (mm)", [numero(v) for v in BITOLAS]),
            ("gama_c", "Coef. min. concreto", None),
            ("gama_s", "Coef. min. aço", None),
            ("interface", "Interface do cálice", [LISA, RUGOSA]),
        )
        corpo = ttk.Frame(self, padding=12)
        corpo.grid()
        for linha, (chave, rotulo, opcoes) in enumerate(campos):
            ttk.Label(corpo, text=rotulo).grid(row=linha, column=0, sticky="w", pady=5)
            if opcoes is None:
                campo = ttk.Entry(corpo, textvariable=self.valores[chave], width=13)
            else:
                campo = ttk.Combobox(
                    corpo, textvariable=self.valores[chave], values=opcoes,
                    state="readonly", width=10,
                )
            campo.grid(row=linha, column=1, padx=(16, 0), sticky="w")
        botoes = ttk.Frame(corpo)
        botoes.grid(row=len(campos), column=0, columnspan=2, pady=(12, 0))
        ttk.Button(botoes, text="OK", command=self.confirmar).pack(side="left", padx=5)
        ttk.Button(botoes, text="Cancelar", command=self.destroy).pack(side="left", padx=5)
        self.bind("<Return>", lambda _: self.confirmar())
        self.bind("<Escape>", lambda _: self.destroy())
        self.grab_set()

    def textos(self) -> dict[str, str]:
        return {chave: var.get() for chave, var in self.valores.items()}

    def confirmar(self) -> None:
        v = self.textos()
        if not all(texto.strip() for texto in v.values()):
            messagebox.showerror("ERRO", "Falta inserção de dados!", parent=self)
            return
        try:
            gama_c, gama_s = ler_numero(v["gama_c"]), ler_numero(v["gama_s"])
        except ValueError:
            messagebox.showerror(
                "ERRO", "Os coeficientes devem ser numéricos.", parent=self
            )
            return
        self.configuracao = Configuracao(
            fck=float(v["fck"]), fyk=ACOS[v["aco"]], fase=int(v["fase"]),
            bitola=ler_numero(v["bitola"]), interface=v["interface"],
            cobrimento=COBRIMENTOS[v["classe"]], gama_c=gama_c, gama_s=gama_s,
        )
        self.destroy()


class JanelaResultado(tk.Toplevel):
    def __init__(self, pai: tk.Misc, texto: str):
        super().__init__(pai)
        self.title("Relatório")
        self.geometry("640x620")
        aplicar_icone(self)
        self.texto = texto
        botoes = ttk.Frame(self, padding=8)
        botoes.pack(side="bottom", fill="x")
        ttk.Button(botoes, text="Fechar", command=self.destroy).pack(side="right")
        ttk.Button(botoes, text="Salvar relatório...", command=self.salvar).pack(
            side="right", padx=8
        )
        barra = ttk.Scrollbar(self)
        barra.pack(side="right", fill="y")
        caixa = tk.Text(
            self, wrap="word", padx=12, pady=8, font=("Segoe UI", 10),
            yscrollcommand=barra.set,
        )
        caixa.pack(fill="both", expand=True)
        barra.configure(command=caixa.yview)
        caixa.tag_configure("alerta", foreground="#b00020", font=("Segoe UI", 10, "bold"))
        for linha in texto.splitlines(keepends=True):
            critica = any(marca in linha for marca in MARCAS_CRITICAS)
            caixa.insert("end", linha, "alerta" if critica else "")
        caixa.configure(state="disabled")

    def salvar(self) -> None:
        caminho = filedialog.asksaveasfilename(
            parent=self, title="Salvar relatório", initialfile="relatorio.rtf",
            defaultextension=".rtf",
            filetypes=[("Rich Text", "*.rtf"), ("Texto", "*.txt")],
        )
        if not caminho:
            return
        try:
            salvar(caminho, self.texto)
        except OSError as erro:
            messagebox.showerror("ERRO", f"Não foi possível salvar:\n{erro}", parent=self)
            return
        if hasattr(os, "startfile") and messagebox.askyesno(
            "AVISO", f"Relatório salvo em:\n{caminho}\n\nDeseja abri-lo?", parent=self
        ):
            try:
                os.startfile(caminho)
            except OSError as erro:
                messagebox.showerror(
                    "ERRO", f"Não foi possível abrir o arquivo:\n{erro}", parent=self
                )


class JanelaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CaliceMe")
        self.resizable(False, False)
        aplicar_icone(self)
        self.configuracao: Configuracao | None = None
        self.textos_configuracao: dict[str, str] = {}
        self.campos: dict[str, tk.StringVar] = {}
        self._montar_menu()

        corpo = ttk.Frame(self, padding=12)
        corpo.grid()
        self.imagens = [
            tk.PhotoImage(master=self, file=str(RECURSOS / nome))
            for nome in ("planta.png", "corte.png")
        ]
        figuras = ttk.Frame(corpo)
        figuras.grid(row=0, column=0, rowspan=2, sticky="n")
        for imagem in self.imagens:
            tk.Label(figuras, image=imagem, bg="white").pack(pady=(0, 8))

        geometria = ttk.LabelFrame(corpo, text="Parâmetros do cálice", padding=10)
        geometria.grid(row=0, column=1, rowspan=2, padx=12, sticky="n")
        for i, (chave, rotulo) in enumerate(GEOMETRIA):
            self._campo(geometria, i, chave, rotulo, "cm")
        cargas = ttk.LabelFrame(corpo, text="Cargas", padding=10)
        cargas.grid(row=0, column=2, sticky="n")
        for i, (chave, rotulo, unidade) in enumerate(CARGAS):
            self._campo(cargas, i, chave, rotulo, unidade)
        ttk.Button(corpo, text="CALCULAR", command=self.calcular).grid(
            row=1, column=2, sticky="sew", ipady=8, pady=(0, 8)
        )

        self.estado = tk.StringVar(self)
        ttk.Label(self, textvariable=self.estado, relief="sunken", padding=4).grid(
            sticky="ew"
        )
        self._atualizar_estado()
        self.bind("<Return>", lambda _: self.calcular())

    def _campo(self, pai, indice: int, chave: str, rotulo: str, unidade: str) -> None:
        self.campos[chave] = tk.StringVar(self)
        ttk.Label(pai, text=rotulo).grid(
            row=2 * indice, column=0, columnspan=2, sticky="w"
        )
        ttk.Entry(pai, textvariable=self.campos[chave], width=9).grid(
            row=2 * indice + 1, column=0, pady=(0, 10), sticky="w"
        )
        ttk.Label(pai, text=unidade).grid(
            row=2 * indice + 1, column=1, padx=4, pady=(0, 10), sticky="w"
        )

    def _montar_menu(self) -> None:
        barra = tk.Menu(self)
        for titulo, item, comando in (
            ("Arquivo", "Sair", self.destroy),
            ("Projeto", "Configurações", self.configurar),
            ("Ajuda", "Sobre...", lambda: messagebox.showinfo("Sobre", SOBRE, parent=self)),
        ):
            menu = tk.Menu(barra, tearoff=False)
            menu.add_command(label=item, command=comando)
            barra.add_cascade(label=titulo, menu=menu)
        self.configure(menu=barra)

    def _atualizar_estado(self) -> None:
        if self.configuracao is None:
            self.estado.set("Defina os materiais em Projeto --> Configurações")
        else:
            v = self.textos_configuracao
            self.estado.set(
                f"C{v['fck']}  |  {v['aco']}  |  {v['classe']}  |  fase {v['fase']}  |  "
                f"Ø {v['bitola']}  |  interface {v['interface'].lower()}"
            )

    def configurar(self) -> None:
        janela = JanelaConfiguracoes(self, self.textos_configuracao)
        self.wait_window(janela)
        if janela.configuracao is not None:
            self.configuracao = janela.configuracao
            self.textos_configuracao = janela.textos()
            self._atualizar_estado()

    def calcular(self) -> None:
        if self.configuracao is None:
            messagebox.showwarning(
                "ATENÇÃO",
                "Os dados não foram completados! Vá para Projeto --> Configurações",
                parent=self,
            )
            return
        if not all(var.get().strip() for var in self.campos.values()):
            messagebox.showerror(
                "ERRO", "Insira todos os dados na caixa de texto!", parent=self
            )
            return
        try:
            entrada = Entrada(**{c: ler_numero(v.get()) for c, v in self.campos.items()})
        except ValueError:
            messagebox.showerror("ERRO", "Use apenas números nos campos.", parent=self)
            return
        try:
            resultado = calcular(self.configuracao, entrada)
        except DadosInvalidos as erro:
            messagebox.showerror("ERRO", str(erro), parent=self)
            return
        JanelaResultado(self, gerar_texto(self.configuracao, entrada, resultado))


def main() -> None:
    JanelaPrincipal().mainloop()
