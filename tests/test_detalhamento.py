# SPDX-FileCopyrightText: 2018-2026 Gustavo Guimarães Cruz
# SPDX-License-Identifier: GPL-3.0-only
import math
import random
from dataclasses import replace

import pytest

from caliceme.calculo import calcular
from caliceme.detalhamento import DetalhamentoInviavel, area, detalhar
from tests.test_calculo import CFG, ENT

CFG16 = replace(CFG, bitola=16)
ENT_OK = replace(ENT, comprimento=72, embutimento_base=9, d_linha=6.7)


def casos_viaveis():
    """Sorteia projetos aprovados, corrigindo d' quando o arranjo pede."""
    sorteio, casos = random.Random(2018), []
    for _ in range(1500):
        hp = sorteio.choice([30, 40, 50, 60, 80])
        cfg = replace(
            CFG, bitola=sorteio.choice([10, 12.5, 16, 20]),
            fck=(fck := sorteio.choice([30, 40, 60])), fck_enchimento=fck, fck_pilar=fck,
        )
        ent = replace(
            ENT, altura_pilar=hp, largura_pilar=sorteio.choice([20, 40, 60]),
            comprimento=sorteio.choice([1.5, 1.8, 2.0]) * hp,
            embutimento_base=0.25 * hp, colarinho=sorteio.choice([15, 20, 25, 30]),
            momento=sorteio.choice([5, 50, 150, 400]), axial=sorteio.choice([50, 300, 1500]),
        )
        for _ in range(6):
            res = calcular(cfg, ent)
            if not res.atende:
                break
            try:
                casos.append((cfg, ent, res, detalhar(cfg, ent, res)))
                break
            except DetalhamentoInviavel as erro:
                if erro.d_linha is None:
                    break
                assert erro.d_linha > ent.d_linha
                ent = replace(ent, d_linha=erro.d_linha)
    return casos


CASOS = casos_viaveis()


def test_varredura_tem_casos():
    assert len(CASOS) > 150


def test_areas_adotadas_cobrem_as_calculadas():
    for _, ent, res, d in CASOS:
        assert d.as_vp >= res.as_vp - 1e-9
        assert d.as_hp >= res.as_hp - 1e-9
        assert d.as_hs >= res.as_hs - 1e-9
        limite = ent.d_linha + 2 * ent.altura_util / 3
        uteis = sum(x <= limite + 1e-9 for x in d.x_costura)
        assert 2 * min(uteis, len(d.y_costura)) * area(d.costura.bitola) >= res.as_vs - 1e-9
        assert d.d_linha_real <= ent.d_linha + 1e-6


def test_barras_cabem_e_respeitam_cobrimento():
    for cfg, ent, _, d in CASOS:
        estribo = d.principal_longitudinal.bitola / 10
        assert d.x_tirante[0] - cfg.bitola / 20 >= cfg.cobrimento + estribo - 1e-9
        assert d.x_tirante[-1] + cfg.bitola / 20 <= ent.colarinho - cfg.cobrimento
        niveis = [*d.niveis_principais, *d.niveis_secundarios]
        passos = [b - a for a, b in zip(niveis, niveis[1:])]
        assert min(passos) >= 5 - 1e-9 and max(passos) <= 20 + 1e-9
        assert niveis[-1] == pytest.approx(ent.comprimento - 5)
        xs = [d.x_tirante[-1], *d.x_costura, ent.altura_calice - d.x_tirante[-1]]
        assert max(b - a for a, b in zip(xs, xs[1:])) <= 10 + 1e-9
        assert d.altura_fundacao >= ent.embutimento_base + 20
        assert d.altura_fundacao >= d.ancoragem + cfg.cobrimento


def test_quantidades_e_comprimentos():
    d = detalhar(CFG16, ENT_OK, calcular(CFG16, ENT_OK))
    assert d.tirante.quantidade == 4 * len(d.x_tirante) == 8
    assert d.costura.quantidade == 2 * (len(d.x_costura) + len(d.y_costura))
    niveis = len(d.niveis_principais) + len(d.niveis_secundarios)
    # Pilar quadrado e mesma bitola: todos os estribos são iguais
    assert d.principal_longitudinal is d.secundario_transversal
    assert d.principal_longitudinal.quantidade == 4 * niveis
    assert d.principal_longitudinal.comprimento == 2 * (84 + 14 + 10)
    # Ø 16, C40: fctd = 0,21 x 40^(2/3)/1,4; lb = 0,4 fyd/fbd
    lb = 0.4 * (500 / 1.15) / (2.25 * 0.21 * 40 ** (2 / 3) / 1.4)
    assert d.ancoragem == math.ceil(lb)


def test_pede_novo_d_linha():
    ent = replace(ENT_OK, d_linha=4)
    with pytest.raises(DetalhamentoInviavel) as erro:
        detalhar(CFG16, ent, calcular(CFG16, ent))
    assert erro.value.d_linha == pytest.approx(6.7)


def test_recusa_dimensionamento_reprovado():
    ent = replace(ENT_OK, comprimento=50)
    res = calcular(CFG16, ent)
    assert not res.atende
    with pytest.raises(DetalhamentoInviavel):
        detalhar(CFG16, ent, res)


def test_dxf_valido(tmp_path):
    ezdxf = pytest.importorskip("ezdxf")
    from caliceme import dxf

    for i, (cfg, ent, _, d) in enumerate(CASOS[:: max(1, len(CASOS) // 12)]):
        arquivo = tmp_path / f"{i}.dxf"
        dxf.salvar(arquivo, cfg, ent, d)
        doc = ezdxf.readfile(arquivo)
        assert not doc.audit().errors
        circulos = doc.modelspace().query('CIRCLE[layer=="CAL_VERTICAL"]')
        assert len(circulos) == 2 * (d.tirante.quantidade + d.costura.quantidade)
        textos = " ".join(t.dxf.text for t in doc.modelspace().query("TEXT"))
        assert "LISTA DE AÇO" in textos and "Ø" in textos
