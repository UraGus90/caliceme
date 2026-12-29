# SPDX-FileCopyrightText: 2018-2026 Gustavo Guimarães Cruz
# SPDX-License-Identifier: GPL-3.0-only
"""Cálculo de cálice com colarinho, interfaces lisa ou rugosa (NBR 9062:2017).

Unidades: forças em kN, momento em kNm, tensões em MPa, comprimentos em cm e
armaduras em cm². Os itens citados nos comentários são da NBR 9062:2017.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

GAMA_F = 1.4
LISA = "Lisa"
RUGOSA = "Rugosa"
OK, AVISO, FALHA = "ok", "aviso", "falha"

FCKS = (25, 30, 35, 40, 45, 50, 55, 60, 70, 80, 90)
ACOS = {"CA-50": 500.0, "CA-60": 600.0}
COBRIMENTOS = {"CA-I": 3.0, "CA-II": 3.0, "CA-III": 4.0, "CA-IV": 5.0}
BITOLAS = (8.0, 10.0, 12.5, 16.0, 20.0, 25.0, 32.0)
FYD_MAX = 435.0  # 7.3.4.2, 7.3.6 d) e 7.3.8

# 7.7.1.2 e 7.3.1.1 b)
SISTEMAS = {
    "Pilar engastado e viga articulada": 1.2,
    "Outro, com carga permanente preponderante": 1.1,
    "Outro, demais casos": 1.2,
}
# 7.3.5.4: atrito no plano entre o colarinho e a fundação
JUNTAS = {
    "Concretagem monolítica": 1.4,
    "Junta rugosa (6.3.4)": 1.0,
    "Junta lisa": 0.6,
}


class DadosInvalidos(ValueError):
    """Entrada fora do domínio em que as fórmulas fazem sentido."""


@dataclass(frozen=True)
class Configuracao:
    fck: float  # concreto do cálice, MPa
    fck_enchimento: float
    fck_pilar: float
    fyk: float  # MPa
    bitola: float  # bitola do tirante, mm
    interface: str  # LISA ou RUGOSA
    cobrimento: float  # cm
    gama_n: float = 1.2
    mu_junta: float = 1.0
    gama_c: float = 1.4
    gama_s: float = 1.15
    fracao_h: float = 0.8  # Hd/Fd no tirante das paredes longitudinais
    alfa: float = 0.5  # parcela de Nd levada pela armadura de suspensão

    @property
    def fcd(self) -> float:
        return self.fck / self.gama_c

    @property
    def fcd_contato(self) -> float:
        """Menor fcd entre cálice, enchimento e pilar (7.7.3.6)."""
        return min(self.fck, self.fck_enchimento, self.fck_pilar) / self.gama_c

    @property
    def fyd(self) -> float:
        return min(self.fyk / self.gama_s, FYD_MAX)


@dataclass(frozen=True)
class Entrada:
    altura_pilar: float  # hp, paralela ao plano do momento
    largura_pilar: float  # bp
    comprimento: float  # L, altura do colarinho (h1 na norma)
    folga: float  # f
    colarinho: float  # C, espessura da parede
    d_linha: float  # d'
    momento: float  # Mk, kNm
    axial: float  # Nk, kN
    transversal: float  # Vk, kN
    embutimento_base: float = 0.0  # h2, trecho do pilar dentro da fundação

    @property
    def altura_calice(self) -> float:
        """H, dimensão externa do colarinho no plano do momento."""
        return 2.0 * self.folga + self.altura_pilar + 2.0 * self.colarinho

    @property
    def altura_util(self) -> float:
        """d da parede longitudinal."""
        return self.altura_calice - self.d_linha

    @property
    def embutimento(self) -> float:
        """Lemb adotado."""
        return self.comprimento + self.embutimento_base


@dataclass(frozen=True)
class Verificacao:
    situacao: str  # OK, AVISO ou FALHA
    texto: str
    item: str  # item da NBR 9062:2017


@dataclass
class Resultado:
    """Armaduras por parede. None significa que não foi possível calcular."""

    k: float = 0.0  # Md / (Nd hp)
    l_emb_min: float = 0.0  # cm
    a: float = 0.0  # posição de Hsfd a partir do topo, cm
    e_nb: float = 0.0  # cm
    atrito: float = 0.0
    h_sfd: float = 0.0  # sem γn, kN
    n_bd: float = 0.0  # kN
    forca_parede: float = 0.0  # Fd = γn Hsfd / 2, kN
    relacao_ad: float = 0.0
    as_suspensao: float = 0.0  # total nas quatro paredes
    as_vp: float | None = None  # vertical principal (tirante)
    as_costura: float | None = None
    as_vs: float | None = None  # vertical secundária
    as_hp: float | None = None  # horizontal principal
    as_hs: float | None = None  # horizontal secundária
    verificacoes: list[Verificacao] = field(default_factory=list)

    @property
    def atende(self) -> bool:
        return all(v.situacao != FALHA for v in self.verificacoes)

    def verificar(self, condicao: bool, sim: str, nao: str, item: str) -> bool:
        self.verificacoes.append(
            Verificacao(OK, sim, item) if condicao else Verificacao(FALHA, nao, item)
        )
        return condicao

    def avisar(self, texto: str, item: str) -> None:
        self.verificacoes.append(Verificacao(AVISO, texto, item))


def _n(valor: float, casas: int = 1) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


def validar(cfg: Configuracao, ent: Entrada) -> None:
    valores = (*vars(cfg).values(), *vars(ent).values())
    if not all(math.isfinite(v) for v in valores if not isinstance(v, str)):
        raise DadosInvalidos("Há valores que não são números finitos.")
    if cfg.interface not in (LISA, RUGOSA):
        raise DadosInvalidos("A interface deve ser Lisa ou Rugosa.")
    materiais = (
        cfg.fck, cfg.fck_enchimento, cfg.fck_pilar, cfg.fyk, cfg.bitola,
        cfg.cobrimento, cfg.mu_junta,
    )
    if min(materiais) <= 0:
        raise DadosInvalidos("Os dados de material devem ser maiores que zero.")
    if min(cfg.gama_c, cfg.gama_s, cfg.gama_n) < 1:
        raise DadosInvalidos("Os coeficientes γ não podem ser menores que 1.")
    if cfg.fracao_h < 0:
        raise DadosInvalidos("Hd/Fd não pode ser negativo.")
    if not 0 <= cfg.alfa <= 0.5:
        raise DadosInvalidos("α deve ficar entre 0 e 0,5 (item 7.7.3.7).")
    if min(ent.altura_pilar, ent.largura_pilar, ent.comprimento, ent.colarinho) <= 0:
        raise DadosInvalidos("hp, bp, L e C devem ser maiores que zero.")
    if min(ent.folga, ent.embutimento_base) < 0 or ent.d_linha <= 0:
        raise DadosInvalidos("f e h2 não podem ser negativos, e d' deve ser positivo.")
    if ent.altura_util <= 0:
        raise DadosInvalidos("d' deve ser menor que a altura do cálice (H).")
    if min(ent.momento, ent.axial, ent.transversal) < 0:
        raise DadosInvalidos(
            "Informe Mk, Nk e Vk em módulo, com Nk de compressão e "
            "Vk no sentido que aumenta o momento."
        )
    if ent.momento == 0 and ent.axial == 0:
        raise DadosInvalidos("Mk e Nk não podem ser ambos nulos.")


def calcular(cfg: Configuracao, ent: Entrada) -> Resultado:
    validar(cfg, ent)
    res = Resultado()
    _esforcos(cfg, ent, res)
    _verificar_geometria(cfg, ent, res)
    _contato_e_armadura_horizontal(cfg, ent, res)
    _parede_longitudinal(cfg, ent, res)
    _armaduras_secundarias(cfg, ent, res)
    return res


def _esforcos(cfg: Configuracao, ent: Entrada, res: Resultado) -> None:
    hp, lemb = ent.altura_pilar, ent.embutimento
    res.k = ent.momento / (ent.axial * 0.01 * hp) if ent.axial else math.inf

    # t = 0 na pequena excentricidade, 1 na grande, linear no meio (7.7.3.4)
    t = min(max((res.k - 0.15) / (2.0 - 0.15), 0.0), 1.0)
    mu_pequena, mu_grande = (0.0, 0.3) if cfg.interface == LISA else (0.3, 0.6)
    res.l_emb_min = max(hp * (1.5 + 0.5 * t), 40.0)  # Tabela 15 e 7.7.2.4
    res.e_nb = 0.25 * hp * t
    res.a = lemb * (1.0 / 6.0 + t * (1.0 / 10.0 - 1.0 / 6.0))
    mu = res.atrito = mu_pequena + t * (mu_grande - mu_pequena)

    md = 100.0 * GAMA_F * ent.momento  # kN cm
    nd = GAMA_F * ent.axial
    vd = GAMA_F * ent.transversal

    # Equação de 7.7.3.1 escrita para enb e a quaisquer. Com enb = h/4 e
    # a = Lemb/10 recai na expressão da norma.
    y = (res.a - mu * (0.5 * hp + res.e_nb)) / (1.0 + mu**2)
    res.h_sfd = (md - nd * (res.e_nb + mu * y) + vd * (lemb - y)) / (
        lemb - 2.0 * res.a + mu * hp
    )
    res.n_bd = (nd - mu * vd) / (1.0 + mu**2)
    res.forca_parede = cfg.gama_n * max(res.h_sfd, 0.0) / 2.0
    if res.h_sfd <= 0:
        res.avisar(
            "Hsfd ≤ 0: a força axial equilibra o momento e valem as armaduras mínimas.",
            "7.7.3",
        )


def _verificar_geometria(cfg: Configuracao, ent: Entrada, res: Resultado) -> None:
    lemb = ent.embutimento
    comparacao = f"Lemb = {_n(lemb)} cm; mínimo {_n(res.l_emb_min)} cm"
    res.verificar(
        lemb >= res.l_emb_min - 1e-9,
        f"Embutimento suficiente ({comparacao}).",
        f"Embutimento insuficiente ({comparacao}).",
        "7.7.2",
    )
    if res.l_emb_min > 180:
        res.avisar("Lemb mínimo acima de 180 cm: a norma pede estudo da ligação.", "7.7.2.5")
    if ent.embutimento_base < 0.1 * lemb:
        res.avisar(
            f"h2 = {_n(ent.embutimento_base)} cm é menor que 0,1 Lemb: considerar "
            "também as pressões na parede posterior, não incluídas neste cálculo.",
            "7.7.3.6",
        )
    res.verificar(
        ent.colarinho >= 15,
        "Espessura do colarinho de pelo menos 15 cm.",
        f"Colarinho de {_n(ent.colarinho)} cm; o mínimo é 15 cm.",
        "7.7.5.1",
    )
    res.verificar(
        cfg.fck_enchimento >= cfg.fck,
        "Enchimento com resistência não inferior à do cálice.",
        "O fck do enchimento é menor que o do cálice.",
        "7.7.5.2",
    )
    res.verificar(
        cfg.fyk <= 500,
        "Aço permitido para o tirante.",
        "CA-60 é encruado a frio e não é permitido no tirante.",
        "7.3.3.10",
    )
    limite = min(10.0 * ent.colarinho / 6.0, 25.0)
    res.verificar(
        cfg.bitola <= limite + 1e-9,
        "Bitola do tirante dentro do limite.",
        f"Tirante de {_n(cfg.bitola)} mm; o máximo é {_n(limite)} mm.",
        "7.3.3.7",
    )
    if 10.0 * ent.colarinho / 8.0 < cfg.bitola <= limite:
        res.avisar(
            "Com esta bitola, o tirante só pode ser ancorado por barra "
            "transversal soldada, e não por alças horizontais.",
            "7.3.3.6",
        )
    minimo_d = cfg.cobrimento + cfg.bitola / 20.0
    res.verificar(
        minimo_d - 1e-9 <= ent.d_linha <= ent.altura_calice / 5.0,
        "Posição do tirante (d') adequada.",
        f"d' = {_n(ent.d_linha)} cm deve ficar entre {_n(minimo_d)} cm (cobrimento) "
        f"e {_n(ent.altura_calice / 5.0)} cm (H/5).",
        "7.3.3.11",
    )


def _contato_e_armadura_horizontal(
    cfg: Configuracao, ent: Entrada, res: Resultado
) -> None:
    forca = 2.0 * res.forca_parede
    tensao = 10.0 * forca / (0.2 * ent.embutimento * ent.largura_pilar)
    limite = 0.4 * cfg.fcd_contato
    comparacao = f"{_n(tensao, 2)} MPa; limite {_n(limite, 2)} MPa"
    if res.verificar(
        tensao <= limite,
        f"Tensão de contato atende ({comparacao}).",
        f"Tensão de contato excessiva ({comparacao}).",
        "7.7.3.6",
    ):
        res.as_hp = 10.0 * res.forca_parede / cfg.fyd  # Figura 27 c)


def _parede_longitudinal(cfg: Configuracao, ent: Entrada, res: Resultado) -> None:
    """Parede como consolo engastado na fundação, sob Hsfd/2 (Figura 27 a)."""
    b, d, forca = ent.colarinho, ent.altura_util, res.forca_parede
    a = ent.comprimento - 0.1 * ent.embutimento
    ad = res.relacao_ad = max(a, 0.0) / d
    if ad > 1.0:
        res.verificar(
            False, "",
            f"a/d = {_n(ad, 2)} > 1: a parede não é consolo curto. "
            "Dimensionar como viga em balanço pela NBR 6118.",
            "7.3.2.2",
        )
        return

    if ad > 0.5:
        as_sv = (0.1 + ad) * 10.0 * forca / cfg.fyd  # 7.3.5.3
    else:
        as_sv = 0.8 * 10.0 * forca / (cfg.fyd * cfg.mu_junta)  # 7.3.5.4
    minimo = 0.04 * b * d * cfg.fck / cfg.fyk  # 7.3.5.2
    as_tirante = max(as_sv + cfg.fracao_h * 10.0 * forca / cfg.fyd, minimo)

    if ad > 0.5:
        # Biela da Figura 27 a), que nasce na faixa carregada de 0,2 Lemb
        seno2 = d**2 / (d**2 + a**2)
        solicitante = 10.0 * forca / (0.2 * ent.embutimento * seno2 * b)
        resistente = 0.85 * cfg.fcd  # 7.3.4.1 b), carga indireta
        nome, item = "Consolo curto: compressão na biela", "7.3.4.1"
    else:
        solicitante = 10.0 * forca / (b * d)
        resistente = min(  # 7.3.4.2
            3.0 + 0.9 * as_tirante / (b * d) * cfg.fyd,
            0.27 * (1.0 - cfg.fck / 250.0) * cfg.fcd,
            8.0,
        )
        nome, item = "Consolo muito curto: cisalhamento", "7.3.4.2"
    comparacao = f"{_n(solicitante, 2)} MPa; limite {_n(resistente, 2)} MPa"
    if not res.verificar(
        solicitante <= resistente,
        f"{nome} atende ({comparacao}).",
        f"{nome} não atende ({comparacao}). Redimensionar.",
        item,
    ):
        return

    # 7.3.6: As/s distribuída em 2d/3, com mínimo de 0,15 b cm²/m
    fator = 0.4 if ad > 0.5 else 0.5
    res.as_vp = as_tirante
    res.as_costura = max(fator * as_sv / d, 0.0015 * b) * 2.0 * d / 3.0
    if ad <= 0.5:
        res.as_costura += 0.0015 * b * d / 3.0  # terço restante


def _armaduras_secundarias(cfg: Configuracao, ent: Entrada, res: Resultado) -> None:
    # 7.7.3.7, dividida entre as quatro paredes
    res.as_suspensao = cfg.alfa * 10.0 * GAMA_F * ent.axial / cfg.fyd
    minimo = 0.25 * ent.colarinho  # 7.7.5.7, aplicado a cada parede
    if res.as_vp is not None and res.as_costura is not None:
        res.as_vs = max(res.as_costura + res.as_suspensao / 4.0, minimo - res.as_vp)
    if res.as_hp is not None:
        res.as_hs = max(  # 7.3.7.2
            0.0015 * ent.altura_calice * ent.colarinho, minimo - res.as_hp
        )


def quantidade_barras(area: float, bitola: float) -> int:
    """Número de barras de `bitola` (mm) que cobre `area` (cm²)."""
    barra = math.pi / 4.0 * (bitola / 10.0) ** 2
    return max(0, math.ceil(area / barra - 1e-9))
