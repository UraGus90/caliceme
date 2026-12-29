# SPDX-FileCopyrightText: 2018-2026 Gustavo Guimarães Cruz
# SPDX-License-Identifier: GPL-3.0-only
"""Arranjo das barras do cálice a partir das áreas calculadas.

Cada parede recebe estribos fechados próprios, que se cruzam nos cantos, e
barras verticais em U invertido (alças) ancoradas na fundação. O arranjo é
simétrico, com tirante nos quatro cantos. Medidas em cm e bitolas em mm.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from caliceme.calculo import Configuracao, Entrada, Resultado

BITOLAS_ESTRIBO = (8.0, 10.0, 12.5)
BITOLAS_COSTURA = (8.0, 10.0, 12.5, 16.0)
ESTRIBO_MAX = 20.0  # espaçamento máximo dos estribos secundários
ESTRIBO_MIN = 5.0
COSTURA_MAX = 10.0  # 7.3.3.12
TOPO = 2.5  # do cobrimento do topo ao primeiro estribo


class DetalhamentoInviavel(ValueError):
    """As barras não cabem na geometria. `d_linha` sugere um novo d', se couber."""

    def __init__(self, texto: str, d_linha: float | None = None):
        super().__init__(texto)
        self.d_linha = d_linha


@dataclass(frozen=True)
class Posicao:
    numero: int
    forma: str  # "U" ou "estribo"
    bitola: float
    quantidade: int
    a: float  # perna do U, ou lado maior do estribo
    b: float  # largura do U, ou lado menor do estribo
    dobra: float  # pé do U, ou gancho do estribo

    @property
    def comprimento(self) -> int:
        return math.ceil(2 * (self.a + self.dobra) + self.b * (1 if self.forma == "U" else 2))

    @property
    def total_m(self) -> float:
        return self.quantidade * self.comprimento / 100.0

    @property
    def peso(self) -> float:
        return self.total_m * area(self.bitola) * 0.785


@dataclass(frozen=True)
class Detalhamento:
    largura: float  # B, dimensão externa perpendicular ao momento
    altura_fundacao: float  # mínima para ancorar as barras
    ancoragem: float
    # Coordenadas a partir da face externa; níveis a partir do topo
    x_tirante: tuple[float, ...]
    x_costura: tuple[float, ...]
    y_costura: tuple[float, ...]
    niveis_principais: tuple[float, ...]
    niveis_secundarios: tuple[float, ...]
    d_linha_real: float
    tirante: Posicao
    costura: Posicao
    principal_longitudinal: Posicao
    principal_transversal: Posicao
    secundario_longitudinal: Posicao
    secundario_transversal: Posicao

    @property
    def posicoes(self) -> tuple[Posicao, ...]:
        return (
            self.tirante, self.costura, self.principal_longitudinal,
            self.principal_transversal, self.secundario_longitudinal,
            self.secundario_transversal,
        )

    # Áreas efetivas por parede, para comparar com as calculadas
    @property
    def as_vp(self) -> float:
        return 2 * len(self.x_tirante) * area(self.tirante.bitola)

    @property
    def as_hp(self) -> float:
        return 2 * len(self.niveis_principais) * area(self.principal_longitudinal.bitola)

    @property
    def as_hs(self) -> float:
        return 2 * len(self.niveis_secundarios) * area(self.secundario_longitudinal.bitola)


def area(bitola: float) -> float:
    return math.pi / 4.0 * (bitola / 10.0) ** 2


def _n(valor: float) -> str:
    return f"{valor:.1f}".replace(".", ",")


def _mandril(bitola: float) -> float:
    """Diâmetro interno de dobra do CA-50 (NBR 6118), cm."""
    return (5.0 if bitola < 20 else 8.0) * bitola / 10.0


def ancoragem_reta(cfg: Configuracao, bitola: float) -> float:
    """Comprimento básico de ancoragem em boa aderência (NBR 6118), cm.

    Admite que o concreto da fundação tem o mesmo fck do cálice.
    """
    if cfg.fck <= 50:
        fctm = 0.3 * cfg.fck ** (2.0 / 3.0)
    else:
        fctm = 2.12 * math.log(1.0 + 0.11 * cfg.fck)
    fbd = 2.25 * 0.7 * fctm / cfg.gama_c
    fi = bitola / 10.0
    return math.ceil(max(fi / 4.0 * cfg.fyd / fbd, 25.0 * fi))


def _igual(inicio: float, fim: float, n: int) -> tuple[float, ...]:
    """n posições de início a fim, inclusive."""
    return tuple(inicio + (fim - inicio) * i / (n - 1) for i in range(n))


def _estribos(cfg: Configuracao, ent: Entrada, res: Resultado):
    """Bitolas e níveis dos estribos principais e secundários."""
    z1 = cfg.cobrimento + TOPO
    zona = min(ent.embutimento / 3.0, ent.comprimento - TOPO)
    for fi_p in BITOLAS_ESTRIBO:
        n = max(2, math.ceil(res.as_hp / (2 * area(fi_p)) - 1e-9))
        passo = min(10.0, (zona - z1) / (n - 1))
        if passo >= ESTRIBO_MIN - 1e-9:
            break
    else:
        raise DetalhamentoInviavel(
            "Os estribos principais não cabem no terço superior do embutimento. "
            "Aumente a espessura ou a altura do colarinho."
        )
    principais = tuple(z1 + i * passo for i in range(n))
    resto = ent.comprimento - 5.0 - principais[-1]
    for fi_s in BITOLAS_ESTRIBO:
        n = max(1, math.ceil(resto / ESTRIBO_MAX), math.ceil(res.as_hs / (2 * area(fi_s)) - 1e-9))
        if resto / n >= ESTRIBO_MIN:
            break
    else:
        raise DetalhamentoInviavel(
            "Os estribos secundários não cabem na altura do colarinho. Aumente L."
        )
    secundarios = tuple(principais[-1] + resto * i / n for i in range(1, n + 1))
    return fi_p, principais, fi_s, secundarios


def _tirante(cfg: Configuracao, ent: Entrada, res: Resultado, borda: float):
    fi = cfg.bitola / 10.0
    if fi > ent.colarinho / 8.0 + 1e-9:
        raise DetalhamentoInviavel(
            f"O tirante é detalhado com alças, que exigem bitola de até C/8 = "
            f"{_n(10 * ent.colarinho / 8)} mm (7.3.3.6). Reduza a bitola ou aumente C."
        )
    x0 = borda + fi / 2.0
    largura = ent.colarinho - 2.0 * x0
    if largura < _mandril(cfg.bitola) + fi:
        raise DetalhamentoInviavel(
            "A alça do tirante não cabe na espessura do colarinho, pelo diâmetro "
            "mínimo de dobra. Reduza a bitola do tirante ou aumente C."
        )
    passo = fi + max(2.5, fi)
    n = max(1, math.ceil(res.as_vp / (2 * area(cfg.bitola)) - 1e-9))
    if (n - 1) * passo > largura + 1e-9:
        raise DetalhamentoInviavel(
            f"São necessárias {n} alças de Ø {_n(cfg.bitola)} mm por canto, que não "
            "cabem. Aumente a bitola do tirante ou a espessura C."
        )
    real = x0 + (n - 1) * passo / 2.0
    if real > ent.d_linha + 1e-6:
        sugerido = math.ceil(real * 10.0 - 1e-6) / 10.0
        raise DetalhamentoInviavel(
            f"Com {n} alça(s) de Ø {_n(cfg.bitola)} mm por canto, o centro do tirante "
            f"fica a {_n(sugerido)} cm da face, mais que o d' informado "
            f"({_n(ent.d_linha)} cm). O cálculo precisa usar esse d'.",
            sugerido,
        )
    return tuple(x0 + i * passo for i in range(n)), real


def _costura(cfg, ent, res, borda, largura_b, x_ultimo):
    """Barras verticais secundárias, com menor consumo entre as opções viáveis."""
    h, c = ent.altura_calice, ent.colarinho
    a = ent.comprimento - 0.1 * ent.embutimento
    y_canto = c - borda - cfg.bitola / 20.0  # perna interna do tirante
    limite_x = ent.d_linha + 2.0 * ent.altura_util / 3.0  # 7.3.6
    opcoes = []
    for passo in (10.0, 7.5, 5.0):
        passo = min(passo, COSTURA_MAX, a)
        for fi in BITOLAS_COSTURA:
            perna = borda + fi / 20.0
            if fi / 10.0 > c / 15.0 + 1e-9 or c - 2 * perna < _mandril(fi) + fi / 10.0:
                continue
            xs, ys = (
                _igual(i, f, max(1, math.ceil((f - i) / passo - 1e-9)) + 1)[1:-1]
                for i, f in ((x_ultimo, h - x_ultimo), (y_canto, largura_b - y_canto))
            )
            uteis = min(sum(x <= limite_x + 1e-9 for x in xs), len(ys))
            if 2 * uteis * area(fi) >= res.as_vs - 1e-9:
                opcoes.append(((len(xs) + len(ys)) * area(fi), fi, xs, ys))
    if not opcoes:
        raise DetalhamentoInviavel(
            "A armadura vertical secundária não cabe com bitola de até C/15 (7.3.3.12). "
            "Aumente a espessura C."
        )
    return min(opcoes)[1:]


def detalhar(cfg: Configuracao, ent: Entrada, res: Resultado) -> Detalhamento:
    if not res.atende or None in (res.as_vp, res.as_vs, res.as_hp, res.as_hs):
        raise DetalhamentoInviavel("O dimensionamento não atende à norma.")
    h, c, cob = ent.altura_calice, ent.colarinho, cfg.cobrimento
    b = ent.largura_pilar + 2.0 * (ent.folga + c)

    fi_p, principais, fi_s, secundarios = _estribos(cfg, ent, res)
    borda = cob + max(fi_p, fi_s) / 10.0
    xs_tirante, real = _tirante(cfg, ent, res, borda)
    fi_c, xs, ys = _costura(cfg, ent, res, borda, b, xs_tirante[-1])

    anc = max(ancoragem_reta(cfg, cfg.bitola), ancoragem_reta(cfg, fi_c))
    altura = max(ent.embutimento_base + 20.0, anc + 5.0 + cob)  # 7.7.5.1
    perna = ent.comprimento - cob + anc
    pe = lambda fi: float(math.ceil(max(fi, 10.0)))  # noqa: E731  10 Ø, mínimo 10 cm

    chaves: dict[tuple, list] = {}

    def somar(nome, forma, fi, quantidade, x, y):
        chaves.setdefault((forma, fi, round(x, 3), round(y, 3)), []).append((nome, quantidade))

    somar("tirante", "U", cfg.bitola, 4 * len(xs_tirante), perna, c - 2 * borda)
    somar("costura", "U", fi_c, 2 * (len(xs) + len(ys)), perna, c - 2 * borda)
    for nome, fi, niveis in (
        ("principal", fi_p, principais), ("secundario", fi_s, secundarios)
    ):
        for sentido, lado in (("longitudinal", h), ("transversal", b)):
            somar(f"{nome}_{sentido}", "estribo", fi, 2 * len(niveis),
                  lado - 2 * cob, c - 2 * cob)

    # Barras iguais compartilham a mesma posição
    posicoes = {}
    for i, ((forma, fi, x, y), usos) in enumerate(chaves.items(), 1):
        pos = Posicao(i, forma, fi, sum(q for _, q in usos), x, y, pe(fi))
        posicoes.update({nome: pos for nome, _ in usos})

    return Detalhamento(
        largura=b, altura_fundacao=5.0 * math.ceil(altura / 5.0), ancoragem=anc,
        x_tirante=xs_tirante, x_costura=xs, y_costura=ys,
        niveis_principais=principais, niveis_secundarios=secundarios,
        d_linha_real=real, **posicoes,
    )
