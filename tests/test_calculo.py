# SPDX-FileCopyrightText: 2018-2026 Gustavo Guimarães Cruz
# SPDX-License-Identifier: GPL-3.0-only
"""Confere o cálculo com a NBR 9062:2017 e com o programa C# de 2018.

gabarito_csharp.txt vem das classes C# originais compiladas. Ele vale para o
que o original já fazia conforme a norma; o restante foi conferido à mão.
"""

import math
from dataclasses import replace
from pathlib import Path

import pytest

from caliceme.calculo import (
    FALHA, Configuracao, DadosInvalidos, Entrada, calcular, quantidade_barras,
)
from caliceme.relatorio import gerar_texto, texto_para_rtf

LINHAS = (
    (Path(__file__).parent / "gabarito_csharp.txt").read_text("utf-8").splitlines()
)
CFG = Configuracao(
    fck=40, fck_enchimento=40, fck_pilar=40, fyk=500, bitola=12.5,
    interface="Rugosa", cobrimento=3,
)
# Mk/(Nk hp) = 2,5: grande excentricidade
ENT = Entrada(
    altura_pilar=40, largura_pilar=40, comprimento=80, folga=5, colarinho=20,
    d_linha=4, momento=100, axial=100, transversal=20,
)


def falhas(res):
    return {v.item for v in res.verificacoes if v.situacao == FALHA}


@pytest.mark.parametrize("linha", LINHAS)
def test_esforcos_como_no_original(linha):
    entradas, resultados, _ = linha.split("|")
    e, r = entradas.split(";"), resultados.split(";")
    m, n, v, hp, c, f, _, dd, fck = map(float, e[:9])
    k = float(r[0].replace("Infinity", "inf").replace("∞", "inf"))
    lemb = 100 * float(r[1])
    ent = Entrada(
        altura_pilar=hp, largura_pilar=hp, comprimento=lemb, folga=f, colarinho=c,
        d_linha=dd, momento=m, axial=n, transversal=v,
    )
    res = calcular(replace(CFG, fck=fck, interface=e[14]), ent)
    assert res.k == pytest.approx(k)
    assert res.l_emb_min == pytest.approx(max(lemb, 40))
    assert res.e_nb == pytest.approx(100 * float(r[3]))
    assert res.atrito == pytest.approx(float(r[4]))
    assert res.n_bd == pytest.approx(float(r[6]))
    if k >= 2:  # fora daí o original usava enb e a da grande excentricidade
        assert res.h_sfd == pytest.approx(float(r[5]))
    gerar_texto(CFG, ent, res)


@pytest.mark.parametrize("momento", [2, 30, 60, 100, 300])
@pytest.mark.parametrize("interface", ["Lisa", "Rugosa"])
def test_hsfd_satisfaz_equilibrio_do_pilar(momento, interface):
    ent = replace(ENT, momento=momento)
    r = calcular(replace(CFG, interface=interface), ent)
    md, nd, vd = 140 * momento, 1.4 * ent.axial, 1.4 * ent.transversal
    mu, lemb, h = r.atrito, ent.embutimento, ent.altura_pilar
    h_inf = r.h_sfd - vd - mu * r.n_bd
    assert nd + mu * h_inf == pytest.approx(r.n_bd + mu * r.h_sfd)
    # Momentos em torno do centro da base
    assert md + vd * lemb + h_inf * r.a == pytest.approx(
        r.h_sfd * (lemb - r.a) + mu * h / 2 * (r.h_sfd + h_inf) + r.n_bd * r.e_nb
    )


def test_exemplo_consolo_curto():
    """Conta feita à mão, passo a passo."""
    r = calcular(CFG, ENT)
    # y = (8 - 0,6 x 30)/1,36 = -7,3529; Hsfd = num/(64 + 24)
    y = -10 / 1.36
    h = (14000 - 140 * (10 + 0.6 * y) + 28 * (80 - y)) / 88
    assert r.h_sfd == pytest.approx(h) == pytest.approx(177.99, abs=0.01)
    fd, fyd, d = 0.6 * h, 500 / 1.15, 86
    ad = 72 / d
    assert r.relacao_ad == pytest.approx(ad)
    sv = (0.1 + ad) * 10 * fd / fyd
    assert r.as_vp == pytest.approx(max(sv + 8 * fd / fyd, 0.04 * 20 * d * 40 / 500))
    assert r.as_hp == pytest.approx(10 * fd / fyd)
    assert r.as_costura == pytest.approx(max(0.4 * sv / d, 0.03) * 2 * d / 3)
    assert r.as_suspensao == pytest.approx(0.5 * 10 * 140 / fyd)
    assert r.as_vs == pytest.approx(r.as_costura + r.as_suspensao / 4)
    assert r.atende


def test_consolo_muito_curto_limita_tensao_resistente():
    ent = replace(ENT, altura_pilar=80, comprimento=60, momento=60)
    r = calcular(CFG, ent)
    assert r.relacao_ad <= 0.5
    fd, fyd, d = r.forca_parede, 500 / 1.15, ent.altura_util
    sv = 8 * fd / fyd
    assert r.as_vp == pytest.approx(max(sv + 8 * fd / fyd, 0.04 * 20 * d * 40 / 500))
    assert r.as_costura == pytest.approx(
        max(0.5 * sv / d, 0.03) * 2 * d / 3 + 0.03 * d / 3
    )
    # Ação alta esbarra no teto de 7.3.4.2, que não depende da armadura
    assert "7.3.4.2" in falhas(calcular(CFG, replace(ent, momento=3000)))


@pytest.mark.parametrize(
    "cfg, ent, item",
    [
        ({}, {"comprimento": 60}, "7.7.2"),
        ({}, {"colarinho": 12}, "7.7.5.1"),
        ({}, {"momento": 900}, "7.7.3.6"),
        ({}, {"momento": 900}, "7.3.4.1"),
        ({}, {"comprimento": 130}, "7.3.2.2"),
        ({}, {"d_linha": 25}, "7.3.3.11"),
        ({}, {"d_linha": 3}, "7.3.3.11"),
        ({"fck_enchimento": 30}, {}, "7.7.5.2"),
        ({"fyk": 600}, {}, "7.3.3.10"),
        ({"bitola": 32}, {}, "7.3.3.7"),
    ],
)
def test_reprova_quando_norma_nao_atendida(cfg, ent, item):
    r = calcular(replace(CFG, **cfg), replace(ENT, **ent))
    assert item in falhas(r) and not r.atende


def test_gama_n_vale_para_armadura_horizontal():
    a, b = (calcular(replace(CFG, gama_n=g), ENT).as_hp for g in (1.0, 1.2))
    assert b == pytest.approx(1.2 * a)


def test_armadura_minima_do_colarinho():
    r = calcular(CFG, replace(ENT, momento=0.1, axial=500, transversal=0))
    assert r.h_sfd <= 0.5
    assert r.as_hp + r.as_hs >= 5 - 1e-9
    assert r.as_vp + r.as_vs >= 5 - 1e-9


def test_fyd_limitado_a_435():
    assert replace(CFG, fyk=600).fyd == 435


@pytest.mark.parametrize(
    "troca",
    [{"momento": -1}, {"d_linha": 95}, {"colarinho": 0}, {"largura_pilar": 0},
     {"momento": 0, "axial": 0}, {"axial": math.nan}, {"embutimento_base": -1}],
)
def test_recusa_entrada_invalida(troca):
    with pytest.raises(DadosInvalidos):
        calcular(CFG, replace(ENT, **troca))


def test_quantidade_de_barras():
    assert quantidade_barras(5.0, 10.0) == 7
    assert quantidade_barras(math.pi / 4, 10.0) == 1
    assert quantidade_barras(0.0, 10.0) == 0


def test_rtf_escapa_acentos():
    assert r"c\u225?lice" in texto_para_rtf("cálice")
