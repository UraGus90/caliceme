import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QComboBox  # noqa: E402

from caliceme.interface import CAMPOS, JanelaPrincipal, ler_numero  # noqa: E402

DADOS = {
    "altura_pilar": "40", "largura_pilar": "40", "comprimento": "72",
    "embutimento_base": "9", "folga": "5", "colarinho": "20", "d_linha": "4",
    "momento": "100", "axial": "100", "transversal": "20", "fck": "40",
    "fck_enchimento": "40", "fck_pilar": "40", "aco": "CA-50", "classe": "CA-II",
    "bitola": "12,5", "interface": "Rugosa", "junta": "Junta rugosa (6.3.4)",
    "sistema": "Pilar engastado e viga articulada",
}


@pytest.fixture
def janela():
    app = QApplication.instance() or QApplication([])
    j = JanelaPrincipal()
    j.show()
    yield j
    j.close()
    app.processEvents()


def preencher(janela, **trocas):
    for chave, valor in {**DADOS, **trocas}.items():
        controle = janela.controles[chave]
        if isinstance(controle, QComboBox):
            controle.setCurrentText(valor)
        else:
            controle.setText(valor)


def test_marca_campos_vazios(janela):
    janela.calcular()
    marcados = {c for c in CAMPOS if janela.controles[c].property("erro")}
    assert marcados == set(DADOS) - {"embutimento_base"}
    assert janela.resultado is None


def test_calcula_e_invalida_ao_alterar(janela):
    preencher(janela)
    janela.calcular()
    assert janela.resultado.atende and janela.botao_salvar.isEnabled()
    assert janela.tabela.isVisibleTo(janela)
    janela.controles["momento"].setText("120")
    assert janela.resultado is None and not janela.botao_salvar.isEnabled()
    assert not janela.tabela.isVisibleTo(janela)


@pytest.mark.parametrize("valor", ["abc", "1.234,5", "nan", "-5", "0"])
def test_mostra_erro_de_entrada(janela, valor):
    preencher(janela, altura_pilar=valor)
    janela.calcular()
    assert janela.resultado is None and janela.erro.isVisibleTo(janela)


@pytest.mark.parametrize("esquema", [Qt.ColorScheme.Light, Qt.ColorScheme.Dark])
@pytest.mark.parametrize(
    "medidas",
    [{}, {"folga": "0"}, {"altura_pilar": "0", "comprimento": "nan"},
     {"altura_pilar": "1e300"}, {"comprimento": "900", "colarinho": "0,1"}],
)
def test_desenha_qualquer_medida(janela, esquema, medidas):
    janela.aplicar_tema(esquema)
    preencher(janela, **medidas)
    assert not janela.grab().isNull()


def test_ler_numero():
    assert ler_numero(" 12,5 ") == ler_numero("12.5") == 12.5
