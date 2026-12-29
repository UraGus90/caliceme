# SPDX-FileCopyrightText: 2018-2026 Gustavo Guimarães Cruz
# SPDX-License-Identifier: GPL-3.0-only
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6.QtCore import QSettings, Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QComboBox, QMessageBox  # noqa: E402

from caliceme.interface import CAMPOS, JanelaPrincipal, ler_numero, traduzir  # noqa: E402

DADOS = {
    "altura_pilar": "40", "largura_pilar": "40", "comprimento": "72",
    "embutimento_base": "9", "folga": "5", "colarinho": "20", "d_linha": "4",
    "momento": "100", "axial": "100", "transversal": "20", "fck": "40",
    "fck_enchimento": "40", "fck_pilar": "40", "aco": "CA-50", "classe": "CA-II",
    "bitola": "12,5", "interface": "Rugosa", "junta": "Junta rugosa (6.3.4)",
    "sistema": "Pilar engastado e viga articulada",
}


@pytest.fixture
def janela(tmp_path, monkeypatch):
    """Janela com preferências em arquivo temporário, sem tocar no registro."""
    arquivo = str(tmp_path / "preferencias.ini")
    monkeypatch.setattr(
        "caliceme.interface.QSettings",
        lambda *_: QSettings(arquivo, QSettings.Format.IniFormat),
    )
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


def test_botao_dxf_so_com_dimensionamento_aprovado(janela):
    assert not janela.botao_dxf.isEnabled()
    preencher(janela, comprimento="50")
    janela.calcular()
    assert not janela.resultado.atende and not janela.botao_dxf.isEnabled()
    preencher(janela)
    janela.calcular()
    assert janela.resultado.atende and janela.botao_dxf.isEnabled()
    janela.controles["folga"].setText("6")
    assert not janela.botao_dxf.isEnabled()


def test_gera_dxf_corrigindo_d_linha(janela, tmp_path, monkeypatch):
    pytest.importorskip("ezdxf")
    from caliceme import interface

    arquivo, perguntas = tmp_path / "calice.dxf", []
    respostas = [QMessageBox.StandardButton.Yes, QMessageBox.StandardButton.No]
    monkeypatch.setattr(
        interface.QMessageBox, "question",
        lambda *a: perguntas.append(a[2]) or respostas[len(perguntas) - 1],
    )
    monkeypatch.setattr(
        interface.QFileDialog, "getSaveFileName", lambda *a: (str(arquivo), "")
    )
    preencher(janela, bitola="16")
    janela.calcular()
    janela.botao_dxf.click()
    assert "d'" in perguntas[0] and "salvo" in perguntas[1]
    assert janela.controles["d_linha"].text() == "6,7"
    assert janela.resultado.atende and arquivo.stat().st_size > 10_000


def test_sobre_traz_licencas(janela):
    assert traduzir(QApplication.instance())
    sobre = janela._janela_sobre()
    assert "GNU GPL" in sobre.text() and "Gustavo Guimarães Cruz" in sobre.text()
    for trecho in ("GNU GENERAL PUBLIC LICENSE", "GNU LESSER", "ezdxf", "NumPy"):
        assert trecho in sobre.detailedText()
    botoes = [b.text().replace("&", "").lower() for b in sobre.buttons()]
    assert any("detalhes" in b for b in botoes), botoes


def test_botao_alterna_e_lembra_o_tema(janela):
    preencher(janela)
    janela.calcular()
    inicial = janela.tema
    janela.botao_tema.click()
    trocado = janela.tema
    assert trocado is not inicial and janela.desenho.tema is trocado
    assert janela.resultado is not None  # não perde o cálculo
    outra = JanelaPrincipal()
    assert outra.tema is trocado
    outra.close()
    janela.botao_tema.click()
    assert janela.tema is inicial
