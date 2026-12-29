"""Compara o port com as classes C# originais.

gabarito_csharp.txt foi gerado compilando Calice.cs e Consolo.cs. Cada linha
tem: entradas | resultados | mensagens. Só há casos com γc = 1,4 e γs = 1,15.
"""

from collections import Counter
from pathlib import Path

import pytest

from caliceme.calculo import (
    Configuracao, DadosInvalidos, Entrada, calcular, quantidade_barras,
)
from caliceme.relatorio import gerar_texto, texto_para_rtf

LINHAS = (
    (Path(__file__).parent / "gabarito_csharp.txt").read_text("utf-8").splitlines()
)


def ler_caso(linha):
    entradas, resultados, mensagens = linha.split("|")
    e = entradas.split(";")
    n = [float(v) for i, v in enumerate(e) if i != 14]
    ent = Entrada(
        momento=n[0], axial=n[1], transversal=n[2], altura_pilar=n[3],
        colarinho=n[4], folga=n[5], comprimento=n[6], d_linha=n[7],
    )
    cfg = Configuracao(
        fck=n[8], fyk=n[9], gama_s=n[10], fase=int(n[12]), bitola=n[13],
        interface=e[14], cobrimento=n[14],
    )
    return cfg, ent, resultados.split(";"), [m.strip() for m in mensagens.split("#")]


@pytest.mark.parametrize("linha", LINHAS)
def test_igual_ao_programa_original(linha):
    cfg, ent, esperado, mensagens = ler_caso(linha)
    r = calcular(cfg, ent)
    # O original deixava 0 na armadura não calculada; aqui ela é None
    obtido = [
        r.k, r.l_emb, r.d_a, r.e_nb, r.atrito, r.h_sfd, r.n_bd, r.as_vss,
        r.as_hp or 0.0, r.as_hs, r.as_vp or 0.0, r.as_costura or 0.0,
    ]
    original = [
        float(v.replace("Infinity", "inf").replace("∞", "inf")) for v in esperado[:12]
    ]
    assert obtido == pytest.approx(original, rel=1e-9, abs=1e-9)
    if r.as_vs is not None:
        assert r.as_vs == pytest.approx(float(esperado[13]), rel=1e-9)
    assert r.mensagens == mensagens
    gerar_texto(cfg, ent, r)


def test_gabarito_cobre_todas_as_mensagens():
    # A oitava, "Redimensionar a cálice...", é inalcançável: a tensão resistente
    # do consolo muito curto cresce mais rápido que a solicitante.
    vistas = Counter(m for linha in LINHAS for m in ler_caso(linha)[3])
    assert len(vistas) == 7, vistas


CFG = Configuracao(fck=40, fyk=500, fase=1, bitola=10, interface="Rugosa", cobrimento=3)
ENT = dict(
    altura_pilar=40, comprimento=80, folga=5, colarinho=15, d_linha=3,
    momento=100, axial=200, transversal=20,
)


@pytest.mark.parametrize(
    "troca",
    [{"momento": -1}, {"d_linha": 80}, {"comprimento": 5}, {"colarinho": 0},
     {"momento": 0, "axial": 0}, {"axial": float("nan")}],
)
def test_recusa_entrada_invalida(troca):
    with pytest.raises(DadosInvalidos):
        calcular(CFG, Entrada(**{**ENT, **troca}))


def test_alerta_quando_L_menor_que_embutimento():
    r = calcular(CFG, Entrada(**{**ENT, "comprimento": 50}))
    assert any("embutimento" in a for a in r.alertas)


def test_quantidade_de_barras():
    assert quantidade_barras(5.0, 10.0) == 7
    assert quantidade_barras(0.0, 10.0) == 0


def test_rtf_escapa_acentos():
    assert r"c\u225?lice" in texto_para_rtf("cálice")
