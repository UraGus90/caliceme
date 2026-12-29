# SPDX-FileCopyrightText: 2018-2026 Gustavo Guimarães Cruz
# SPDX-License-Identifier: GPL-3.0-only
"""Janela principal do CaliceMe, em Qt (PySide6)."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import (
    QEvent, QLibraryInfo, QSettings, QSize, QStandardPaths, Qt, QTranslator, QUrl,
)
from PySide6.QtGui import QColor, QDesktopServices, QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QComboBox, QFileDialog, QFrame, QGridLayout,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox, QPushButton,
    QScrollArea, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from caliceme import __version__
from caliceme.calculo import (
    ACOS, AVISO, BITOLAS, COBRIMENTOS, FALHA, FCKS, JUNTAS, LISA, OK, RUGOSA, SISTEMAS,
    Configuracao, DadosInvalidos, Entrada, Resultado, calcular, quantidade_barras,
)
from caliceme.desenho import Desenho
from caliceme.detalhamento import Detalhamento, DetalhamentoInviavel, detalhar
from caliceme.relatorio import ROTULOS, armaduras, gerar_texto, numero, salvar
from caliceme.tema import CLARO, ESCURO, RECURSOS, estilo

TEMAS = {"claro": Qt.ColorScheme.Light, "escuro": Qt.ColorScheme.Dark}
REPOSITORIO = "https://github.com/UraGus90/caliceme"
LICENCAS = ("LICENSE", "LICENCAS-TERCEIROS.txt")  # na raiz do projeto e do pacote
SOBRE = f"""<h3>CaliceMe {__version__}</h3>
<p>Programa para fins acadêmicos desenvolvido por Gustavo Guimarães Cruz.</p>
<p>Cálculo de armadura de cálice pré-moldado com colarinho, de interface lisa ou
rugosa, segundo a NBR 9062:2017.</p>
<p>Copyright © 2018-2026 Gustavo Guimarães Cruz. Software livre sob a licença
<a href="https://www.gnu.org/licenses/gpl-3.0.html">GNU GPL versão 3</a>, SEM NENHUMA
GARANTIA. Os textos completos estão em "Mostrar detalhes".</p>
<p>Código-fonte: <a href="{REPOSITORIO}">{REPOSITORIO}</a></p>
<p>Os resultados, bem como a utilização do programa, são de total responsabilidade
do usuário.</p>
<p>Bugs ou dúvidas de utilização: ggcengc@gmail.com</p>"""


@dataclass(frozen=True)
class Campo:
    chave: str
    rotulo: str
    unidade: str = ""
    padrao: str = ""
    opcoes: tuple[str, ...] = ()
    largo: bool = False
    dica: str = ""


_FCK = tuple(str(v) for v in FCKS)
SECOES: tuple[tuple[str, tuple[Campo, ...]], ...] = (
    ("Geometria", (
        Campo("altura_pilar", "Altura do pilar, hp", "cm",
              dica="Dimensão do pilar paralela ao plano do momento"),
        Campo("largura_pilar", "Largura do pilar, bp", "cm"),
        Campo("comprimento", "Altura do colarinho, L", "cm"),
        Campo("embutimento_base", "Embut. na base, h2", "cm", "0",
              dica="Trecho do pilar embutido na fundação, abaixo do colarinho. "
                   "Soma-se a L no comprimento de embutimento"),
        Campo("folga", "Folga, f", "cm"),
        Campo("colarinho", "Espessura, C", "cm", dica="Mínimo de 15 cm (7.7.5.1)"),
        Campo("d_linha", "Distância d'", "cm",
              dica="Da face externa do colarinho ao centro do tirante"),
    )),
    ("Ações características", (
        Campo("momento", "Momento, Mk", "kNm", dica="No topo do cálice, em módulo"),
        Campo("axial", "Força axial, Nk", "kN", dica="Compressão, em módulo"),
        Campo("transversal", "Força cortante, Vk", "kN",
              dica="No sentido que aumenta o momento"),
    )),
    ("Materiais", (
        Campo("fck", "fck do cálice", "MPa", opcoes=_FCK),
        Campo("fck_enchimento", "fck do enchimento", "MPa", opcoes=_FCK),
        Campo("fck_pilar", "fck do pilar", "MPa", opcoes=_FCK),
        Campo("aco", "Aço", opcoes=tuple(ACOS)),
        Campo("classe", "Classe de agressividade", opcoes=tuple(COBRIMENTOS)),
        Campo("bitola", "Bitola do tirante", "mm",
              opcoes=tuple(numero(b) for b in BITOLAS)),
        Campo("gama_c", "γc", padrao="1,4"),
        Campo("gama_s", "γs", padrao="1,15"),
    )),
    ("Critérios", (
        Campo("interface", "Interface pilar e cálice", opcoes=(LISA, RUGOSA), largo=True),
        Campo("junta", "Junta do colarinho com a fundação", opcoes=tuple(JUNTAS),
              largo=True),
        Campo("sistema", "Sistema estrutural (γn)", opcoes=tuple(SISTEMAS), largo=True),
        Campo("fracao_h", "Hd/Fd no tirante", padrao="0,8",
              dica="Força adicional no tirante das paredes (7.3.9). "
                   "0,8 é o valor do programa original, a favor da segurança"),
        Campo("alfa", "Suspensão, α", padrao="0,5",
              dica="Parcela de Nd levada pela armadura de suspensão, até 0,5 (7.7.3.7)"),
    )),
)
CAMPOS = {c.chave: c for _, campos in SECOES for c in campos}
CHAVES_ENTRADA = tuple(Entrada.__dataclass_fields__)


def ler_numero(texto: str) -> float:
    """Aceita vírgula ou ponto como separador decimal."""
    return float(texto.strip().replace(",", "."))


def rotulo(texto: str, nome: str = "", quebra: bool = False) -> QLabel:
    r = QLabel(texto)
    r.setObjectName(nome)
    r.setWordWrap(quebra)
    return r


class Seletor(QComboBox):
    """Lista que não muda de valor quando se rola o painel com o mouse."""

    def wheelEvent(self, evento) -> None:
        evento.ignore()


class JanelaPrincipal(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CaliceMe")
        self.setWindowIcon(QIcon(str(RECURSOS / "caliceme.ico")))
        self.resize(1240, 800)
        self.setMinimumSize(960, 600)
        self.controles: dict[str, QLineEdit | QComboBox] = {}
        self.texto_relatorio: str | None = None
        self.resultado: Resultado | None = None
        self.dados: tuple[Configuracao, Entrada] | None = None
        self.tema = CLARO

        raiz = QGridLayout(self)
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.setSpacing(0)
        raiz.setColumnStretch(1, 1)
        raiz.setRowStretch(0, 1)
        raiz.addWidget(self._painel_dados(), 0, 0)
        raiz.addWidget(self._rodape(), 1, 0)
        raiz.addWidget(self._area_resultados(), 0, 1, 2, 1)

        QShortcut(QKeySequence.StandardKey.Save, self, self.salvar_relatorio)
        for tecla in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            QShortcut(QKeySequence(tecla), self, self.calcular)
        # A escolha feita no botão vale mais que o tema do Windows
        self.preferencias = QSettings("CaliceMe", "CaliceMe")
        dicas = QApplication.styleHints()
        salvo = TEMAS.get(self.preferencias.value("tema"))
        if salvo is not None:
            dicas.setColorScheme(salvo)
        dicas.colorSchemeChanged.connect(self.aplicar_tema)
        self.aplicar_tema(salvo or dicas.colorScheme())
        self.controles["altura_pilar"].setFocus()

    # Montagem -------------------------------------------------------------

    def _painel_dados(self) -> QScrollArea:
        conteudo = QWidget(objectName="conteudo")
        grade = QGridLayout(conteudo)
        grade.setContentsMargins(18, 14, 18, 18)
        grade.setHorizontalSpacing(12)
        grade.setVerticalSpacing(4)
        grade.setColumnStretch(0, 1)
        grade.setColumnStretch(1, 1)
        linha = 0
        for titulo, campos in SECOES:
            if linha:
                grade.setRowMinimumHeight(linha, 14)
                linha += 1
            grade.addWidget(rotulo(titulo, "secao"), linha, 0, 1, 2)
            linha += 1
            coluna = 0
            for campo in campos:
                if campo.largo and coluna:
                    linha, coluna = linha + 1, 0
                grade.addWidget(self._campo(campo), linha, coluna, 1, 2 if campo.largo else 1)
                coluna = 0 if campo.largo else 1 - coluna
                if coluna == 0:
                    linha += 1
            linha += coluna
        grade.setRowStretch(linha, 1)
        area = QScrollArea(objectName="painel")
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        area.setFixedWidth(370)
        area.setWidget(conteudo)
        return area

    def _campo(self, campo: Campo) -> QWidget:
        caixa = QWidget(objectName="conteudo")
        leiaute = QVBoxLayout(caixa)
        leiaute.setContentsMargins(0, 2, 0, 4)
        leiaute.setSpacing(3)
        texto = campo.rotulo + (f" ({campo.unidade})" if campo.unidade else "")
        legenda = rotulo(texto, "suave")
        if campo.opcoes:
            controle = Seletor()
            controle.addItems(campo.opcoes)
            controle.setPlaceholderText("Selecione")
            controle.setCurrentIndex(-1)
            controle.setMinimumContentsLength(6)
            controle.setSizeAdjustPolicy(
                QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
            )
            controle.currentIndexChanged.connect(lambda _: self._mudou(campo.chave))
        else:
            controle = QLineEdit(campo.padrao)
            controle.textChanged.connect(lambda _: self._mudou(campo.chave))
        controle.setAccessibleName(texto)
        controle.setToolTip(campo.dica)
        legenda.setToolTip(campo.dica)
        legenda.setBuddy(controle)
        controle.installEventFilter(self)
        self.controles[campo.chave] = controle
        leiaute.addWidget(legenda)
        leiaute.addWidget(controle)
        return caixa

    def _rodape(self) -> QFrame:
        quadro = QFrame(objectName="rodape")
        leiaute = QVBoxLayout(quadro)
        leiaute.setContentsMargins(18, 12, 18, 12)
        self.erro = rotulo("", "erro", quebra=True)
        self.erro.hide()
        botao = QPushButton("Calcular", objectName="principal")
        botao.setToolTip("Enter")
        botao.clicked.connect(self.calcular)
        leiaute.addWidget(self.erro)
        leiaute.addWidget(botao)
        return quadro

    def _area_resultados(self) -> QScrollArea:
        conteudo = QWidget()
        coluna = QVBoxLayout(conteudo)
        coluna.setContentsMargins(20, 14, 20, 20)
        coluna.setSpacing(12)

        topo = QHBoxLayout()
        topo.addWidget(rotulo("CaliceMe", "titulo"))
        topo.addWidget(rotulo("Cálice com colarinho, NBR 9062:2017", "suave"))
        topo.addStretch()
        self.botao_salvar = QPushButton("Salvar relatório")
        self.botao_salvar.setToolTip("Ctrl+S")
        self.botao_salvar.setEnabled(False)
        self.botao_salvar.clicked.connect(self.salvar_relatorio)
        self.botao_dxf = QPushButton("Gerar DXF")
        self.botao_dxf.clicked.connect(self.gerar_dxf)
        self._liberar_dxf(None)
        sobre = QPushButton("Sobre")
        sobre.clicked.connect(lambda: self._janela_sobre().exec())
        topo.addWidget(self.botao_dxf)
        topo.addWidget(self.botao_salvar)
        topo.addWidget(sobre)
        self.botao_tema = QPushButton(objectName="icone")
        self.botao_tema.setIconSize(QSize(18, 18))
        self.botao_tema.clicked.connect(self.alternar_tema)
        topo.addWidget(self.botao_tema)
        coluna.addLayout(topo)

        cartao, leiaute = self._cartao()
        self.desenho = Desenho()
        leiaute.addWidget(self.desenho)
        coluna.addWidget(cartao, 1)

        cartao, leiaute = self._cartao()
        self.situacao = rotulo("Preencha os dados e calcule", "situacao", quebra=True)
        self.resumo = rotulo(
            "As armaduras de cada parede e as verificações da norma aparecem aqui.",
            "suave", quebra=True,
        )
        leiaute.addWidget(self.situacao)
        leiaute.addWidget(self.resumo)
        self.tabela = self._tabela()
        leiaute.addWidget(self.tabela)
        self.verificacoes = rotulo("", quebra=True)
        self.verificacoes.setTextFormat(Qt.TextFormat.RichText)
        self.verificacoes.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        leiaute.addWidget(self.verificacoes)
        self.tabela.hide()
        self.verificacoes.hide()
        coluna.addWidget(cartao)

        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setWidget(conteudo)
        self.area_direita = area
        return area

    @staticmethod
    def _cartao() -> tuple[QFrame, QVBoxLayout]:
        quadro = QFrame(objectName="cartao")
        leiaute = QVBoxLayout(quadro)
        leiaute.setContentsMargins(16, 12, 16, 14)
        leiaute.setSpacing(8)
        return quadro, leiaute

    def _tabela(self) -> QTableWidget:
        tabela = QTableWidget(4, 2 + len(BITOLAS))
        tabela.setHorizontalHeaderLabels(
            ["Armadura por parede", "Área (cm²)", *(f"Ø {numero(b)}" for b in BITOLAS)]
        )
        tabela.verticalHeader().hide()
        tabela.setShowGrid(False)
        tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabela.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        tabela.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        tabela.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        cabecalho = tabela.horizontalHeader()
        cabecalho.setFixedHeight(34)
        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        cabecalho.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        cabecalho.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        tabela.horizontalHeaderItem(0).setTextAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        return tabela

    # Comportamento --------------------------------------------------------

    def aplicar_tema(self, esquema) -> None:
        self.tema = ESCURO if esquema == Qt.ColorScheme.Dark else CLARO
        self.setStyleSheet(estilo(self.tema))
        escuro = self.tema is ESCURO
        dica = f"Mudar para o tema {'claro' if escuro else 'escuro'}"
        self.botao_tema.setIcon(QIcon(str(RECURSOS / ("sol.svg" if escuro else "lua.svg"))))
        self.botao_tema.setToolTip(dica)
        self.botao_tema.setAccessibleName(dica)
        self.desenho.tema = self.tema
        self.desenho.update()
        if self.resultado is not None:
            self._mostrar(self.resultado)

    def alternar_tema(self) -> None:
        nome = "claro" if self.tema is ESCURO else "escuro"
        self.preferencias.setValue("tema", nome)
        QApplication.styleHints().setColorScheme(TEMAS[nome])  # muda também a moldura
        self.aplicar_tema(TEMAS[nome])

    def eventFilter(self, objeto, evento) -> bool:
        if evento.type() == QEvent.Type.FocusIn:
            self.desenho.destacar(
                next((k for k, c in self.controles.items() if c is objeto), None)
            )
        return super().eventFilter(objeto, evento)

    def _texto(self, chave: str) -> str:
        controle = self.controles[chave]
        if isinstance(controle, QComboBox):
            return controle.currentText() if controle.currentIndex() >= 0 else ""
        return controle.text().strip()

    def _marcar(self, chave: str, erro: bool) -> None:
        controle = self.controles[chave]
        if bool(controle.property("erro")) != erro:
            controle.setProperty("erro", erro)
            controle.style().unpolish(controle)
            controle.style().polish(controle)

    def _mudou(self, chave: str) -> None:
        self._marcar(chave, False)
        self.erro.hide()
        medidas = {}
        for k in CHAVES_ENTRADA:
            try:
                medidas[k] = ler_numero(self._texto(k))
            except ValueError:
                continue
        self.desenho.atualizar(medidas)
        if self.resultado is not None:
            self.resultado = self.dados = None
            self.texto_relatorio = self.desenho.lemb_min = None
            self.botao_salvar.setEnabled(False)
            self._liberar_dxf(None)
            self.tabela.hide()
            self.verificacoes.hide()
            self.situacao.setStyleSheet("")
            self.situacao.setText("Dados alterados")
            self.resumo.setText("Calcule de novo para atualizar os resultados.")

    def _liberar_dxf(self, res: Resultado | None) -> None:
        """O detalhamento só fica disponível com todas as verificações atendidas."""
        self.botao_dxf.setEnabled(res is not None and res.atende)
        if res is None:
            dica = "Disponível depois de calcular"
        elif res.atende:
            dica = "Detalhamento do cálice: formas, armação e lista de aço"
        else:
            dica = "Indisponível: há verificações da norma não atendidas"
        self.botao_dxf.setToolTip(dica)

    def _janela_sobre(self) -> QMessageBox:
        raiz = Path(__file__).parent.parent
        janela = QMessageBox(self)
        janela.setWindowTitle("Sobre")
        janela.setIconPixmap(self.windowIcon().pixmap(64, 64))
        janela.setTextFormat(Qt.TextFormat.RichText)
        janela.setText(SOBRE)
        janela.setDetailedText(
            "\n\n".join((raiz / nome).read_text("utf-8") for nome in LICENCAS)
        )
        return janela

    def _mostrar_erro(self, texto: str) -> None:
        self.erro.setText(texto)
        self.erro.show()

    def _ler(self) -> tuple[Configuracao, Entrada] | None:
        vazios, invalidos, n = [], [], {}
        for chave, campo in CAMPOS.items():
            texto = self._texto(chave)
            if not texto:
                vazios.append(chave)
            elif not campo.opcoes:
                try:
                    n[chave] = ler_numero(texto)
                except ValueError:
                    invalidos.append(chave)
        if vazios or invalidos:
            for chave in vazios + invalidos:
                self._marcar(chave, True)
            partes = []
            if vazios:
                partes.append(f"Preencha os campos marcados ({len(vazios)}).")
            if invalidos:
                nomes = ", ".join(CAMPOS[c].rotulo for c in invalidos)
                partes.append(f"Use um número em: {nomes}.")
            self._mostrar_erro(" ".join(partes))
            self.controles[next(c for c in CAMPOS if c in vazios + invalidos)].setFocus()
            return None
        cfg = Configuracao(
            fck=float(self._texto("fck")),
            fck_enchimento=float(self._texto("fck_enchimento")),
            fck_pilar=float(self._texto("fck_pilar")),
            fyk=ACOS[self._texto("aco")],
            bitola=ler_numero(self._texto("bitola")),
            interface=self._texto("interface"),
            cobrimento=COBRIMENTOS[self._texto("classe")],
            gama_n=SISTEMAS[self._texto("sistema")],
            mu_junta=JUNTAS[self._texto("junta")],
            **{k: n[k] for k in ("gama_c", "gama_s", "fracao_h", "alfa")},
        )
        return cfg, Entrada(**{k: n[k] for k in CHAVES_ENTRADA})

    def calcular(self) -> None:
        dados = self._ler()
        if dados is None:
            return
        try:
            res = calcular(*dados)
        except DadosInvalidos as erro:
            self._mostrar_erro(str(erro))
            return
        self.erro.hide()
        self.resultado, self.dados = res, dados
        self.texto_relatorio = gerar_texto(*dados, res)
        self.botao_salvar.setEnabled(True)
        self._liberar_dxf(res)
        self.desenho.lemb_min = res.l_emb_min
        self.desenho.update()
        self._mostrar(res)

    def _mostrar(self, res: Resultado) -> None:
        t = self.tema
        cores = {OK: t.ok, AVISO: t.aviso, FALHA: t.falha}
        n_falhas = sum(v.situacao == FALHA for v in res.verificacoes)
        if n_falhas:
            plural = "verificação não atendida" if n_falhas == 1 else "verificações não atendidas"
            self.situacao.setText(f"Não atende: {n_falhas} {plural}")
        else:
            self.situacao.setText("Atende às verificações realizadas")
        self.situacao.setStyleSheet(f"color: {t.falha if n_falhas else t.ok};")
        self.resumo.setText(
            f"Lemb mínimo {numero(res.l_emb_min, 1)} cm   •   μ {numero(res.atrito, 3)}   •   "
            f"Hsfd {numero(res.h_sfd, 1)} kN   •   Nbd {numero(res.n_bd, 1)} kN   •   "
            f"a/d {numero(res.relacao_ad, 2)}"
        )
        self._preencher_tabela(res)
        ordem = {FALHA: 0, AVISO: 1, OK: 2}
        linhas = "".join(
            f'<tr><td style="color:{cores[v.situacao]}; font-weight:600; padding:3px 14px 3px 0;'
            f' white-space:nowrap">{ROTULOS[v.situacao].capitalize()}</td>'
            f'<td style="padding:3px 14px 3px 0">{v.texto.replace("<", "&lt;")}</td>'
            f'<td style="color:{t.suave}; padding:3px 0; white-space:nowrap">{v.item}</td></tr>'
            for v in sorted(res.verificacoes, key=lambda v: ordem[v.situacao])
        )
        self.verificacoes.setText(f'<table width="100%">{linhas}</table>')
        self.tabela.show()
        self.verificacoes.show()

    def _preencher_tabela(self, res: Resultado) -> None:
        self.tabela.clearSpans()
        self.tabela.clearContents()
        centro = Qt.AlignmentFlag.AlignCenter
        for i, (nome, simbolo, area) in enumerate(armaduras(res)):
            self.tabela.setItem(i, 0, QTableWidgetItem(f"{nome} ({simbolo})"))
            if area is None:
                item = QTableWidgetItem("Não calculada, ver verificações")
                item.setForeground(QColor(self.tema.falha))
                self.tabela.setItem(i, 1, item)
                self.tabela.setSpan(i, 1, 1, 1 + len(BITOLAS))
                continue
            textos = [f"{area:.2f}".replace(".", ",")]
            textos += [str(quantidade_barras(area, b)) for b in BITOLAS]
            for j, texto in enumerate(textos, 1):
                item = QTableWidgetItem(texto)
                item.setTextAlignment(centro)
                self.tabela.setItem(i, j, item)
        self.tabela.resizeRowsToContents()
        altura = self.tabela.horizontalHeader().height() + 4
        altura += sum(self.tabela.rowHeight(i) for i in range(self.tabela.rowCount()))
        self.tabela.setFixedHeight(altura)

    def salvar_relatorio(self) -> None:
        if self.texto_relatorio is None:
            return
        texto = self.texto_relatorio
        self._gravar(
            "Salvar relatório", "relatorio.rtf", "Rich Text (*.rtf);;Texto (*.txt)",
            lambda caminho: salvar(caminho, texto),
        )

    def _detalhar(self) -> Detalhamento | None:
        """Arranja as barras e, com o aval do usuário, corrige d' e recalcula."""
        while self.resultado is not None and self.resultado.atende:
            try:
                return detalhar(*self.dados, self.resultado)
            except DetalhamentoInviavel as erro:
                if erro.d_linha is None:
                    QMessageBox.warning(self, "Detalhamento", str(erro))
                    return None
                novo = numero(erro.d_linha)
                resposta = QMessageBox.question(
                    self, "Detalhamento",
                    f"{erro}\n\nMudar d' para {novo} cm e recalcular?",
                )
                if resposta != QMessageBox.StandardButton.Yes:
                    return None
                self.controles["d_linha"].setText(novo)
                self.calcular()
        QMessageBox.warning(
            self, "Detalhamento",
            "Com o novo d', o dimensionamento deixou de atender à norma. "
            "Veja as verificações.",
        )
        return None

    def gerar_dxf(self) -> None:
        if self.resultado is None or not self.resultado.atende:
            return
        det = self._detalhar()
        if det is None:
            return
        from caliceme import dxf  # carregado só aqui para não atrasar a abertura

        cfg, ent = self.dados
        self._gravar(
            "Salvar detalhamento", "calice.dxf", "DXF (*.dxf)",
            lambda caminho: dxf.salvar(caminho, cfg, ent, det),
        )

    def _gravar(self, titulo: str, nome: str, filtro: str, gravar) -> None:
        pasta = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.DocumentsLocation
        )
        caminho, _ = QFileDialog.getSaveFileName(
            self, titulo, str(Path(pasta) / nome), filtro
        )
        if not caminho:
            return
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        falha = None
        try:
            gravar(caminho)
        except OSError as erro:
            falha = erro
        finally:
            QApplication.restoreOverrideCursor()
        if falha is not None:
            QMessageBox.critical(self, "CaliceMe", f"Não foi possível salvar:\n{falha}")
            return
        resposta = QMessageBox.question(
            self, "CaliceMe", f"Arquivo salvo em:\n{caminho}\n\nDeseja abri-lo?"
        )
        if resposta == QMessageBox.StandardButton.Yes:
            QDesktopServices.openUrl(QUrl.fromLocalFile(caminho))


def traduzir(app: QApplication) -> bool:
    """Botões padrão do Qt (Sim, Não, Mostrar detalhes) em português."""
    tradutor = QTranslator(app)
    pasta = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    return tradutor.load("qtbase_pt_BR", pasta) and app.installTranslator(tradutor)


def main() -> None:
    app = QApplication(sys.argv)
    traduzir(app)
    app.setStyle("Fusion")
    janela = JanelaPrincipal()
    janela.show()
    sys.exit(app.exec())
