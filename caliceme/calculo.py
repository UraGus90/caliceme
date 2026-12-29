"""Cálculo do cálice, portado de Calice.cs e Consolo.cs (CaliceMe 0.1, 2018).

Unidades: forças em kN, momento em kNm, tensões em MPa, seções em cm e
armaduras em cm². Os comprimentos l_emb, d_a e e_nb ficam em metros, como no
programa original.

As fórmulas são as do original. O que ele não verificava é apontado em
`Resultado.alertas`, sem alterar os valores calculados.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

GAMA_F = 1.4  # majoração das ações, fixa no programa original
LISA = "Lisa"
RUGOSA = "Rugosa"

FCKS = (25, 30, 35, 40, 45, 50, 55, 60, 70, 80, 90)
ACOS = {"CA-50": 500.0, "CA-60": 600.0}
GAMA_N = {1: 1.1, 2: 1.2}  # por número de fases de construção
COBRIMENTOS = {"CA-I": 3.0, "CA-II": 3.0, "CA-III": 4.0, "CA-IV": 5.0}
BITOLAS = (8.0, 10.0, 12.5, 16.0, 20.0, 25.0, 32.0)


class DadosInvalidos(ValueError):
    """Entrada fora do domínio em que as fórmulas fazem sentido."""


@dataclass(frozen=True)
class Configuracao:
    fck: float  # MPa
    fyk: float  # MPa
    fase: int  # 1 ou 2 fases de construção
    bitola: float  # bitola do tirante, mm
    interface: str  # LISA ou RUGOSA
    cobrimento: float  # cm
    gama_c: float = 1.4
    gama_s: float = 1.15

    @property
    def gama_n(self) -> float:
        return GAMA_N[self.fase]

    @property
    def fcd(self) -> float:
        return self.fck / self.gama_c

    @property
    def fyd(self) -> float:
        return self.fyk / self.gama_s


@dataclass(frozen=True)
class Entrada:
    altura_pilar: float  # hp, cm
    comprimento: float  # L, cm
    folga: float  # f, cm
    colarinho: float  # C, cm
    d_linha: float  # d', cm
    momento: float  # Mk, kNm
    axial: float  # Nk, kN
    transversal: float  # Vk, kN

    @property
    def altura_calice(self) -> float:
        """H, cm."""
        return 2.0 * self.folga + self.altura_pilar + 2.0 * self.colarinho

    @property
    def altura_util(self) -> float:
        """d, cm."""
        return self.altura_calice - self.d_linha


@dataclass
class Resultado:
    """Armadura igual a None significa que ela não foi calculada."""

    k: float = 0.0  # excentricidade relativa, Mk / (Nk hp)
    l_emb: float = 0.0  # comprimento de embutimento, m
    d_a: float = 0.0  # posição de Hsfd a partir do topo, m
    e_nb: float = 0.0  # excentricidade de Nbd, m
    atrito: float = 0.0
    h_sfd: float = 0.0  # kN
    n_bd: float = 0.0  # kN
    as_vss: float = 0.0  # cm²
    as_vp: float | None = None  # vertical principal (tirante)
    as_costura: float | None = None
    as_vs: float | None = None  # vertical secundária
    as_hp: float | None = None  # horizontal principal
    as_hs: float = 0.0  # horizontal secundária
    mensagens: list[str] = field(default_factory=list)  # avisos do original
    alertas: list[str] = field(default_factory=list)  # verificações novas


def validar(cfg: Configuracao, ent: Entrada) -> None:
    valores = (*vars(cfg).values(), *vars(ent).values())
    if not all(math.isfinite(v) for v in valores if not isinstance(v, str)):
        raise DadosInvalidos("Há valores que não são números finitos.")
    if cfg.interface not in (LISA, RUGOSA):
        raise DadosInvalidos("A interface deve ser Lisa ou Rugosa.")
    if cfg.fase not in GAMA_N:
        raise DadosInvalidos("A fase de construção deve ser 1 ou 2.")
    if min(cfg.fck, cfg.fyk, cfg.bitola, cfg.cobrimento) <= 0:
        raise DadosInvalidos("Os dados de material devem ser maiores que zero.")
    if min(cfg.gama_c, cfg.gama_s) < 1:
        raise DadosInvalidos("Os coeficientes de minoração não podem ser menores que 1.")
    if min(ent.altura_pilar, ent.comprimento, ent.colarinho) <= 0:
        raise DadosInvalidos("hp, L e C devem ser maiores que zero.")
    if min(ent.folga, ent.d_linha) < 0:
        raise DadosInvalidos("f e d' não podem ser negativos.")
    if ent.altura_util <= 0:
        raise DadosInvalidos("d' deve ser menor que a altura do cálice (H).")
    if min(ent.momento, ent.axial, ent.transversal) < 0:
        raise DadosInvalidos(
            "Informe Mk, Nk e Vk em módulo, com Nk de compressão e "
            "Vk no sentido que aumenta o momento."
        )
    if ent.momento == 0 and ent.axial == 0:
        raise DadosInvalidos("Mk e Nk não podem ser ambos nulos.")
    if ent.comprimento <= _desconto_tirante(cfg):
        raise DadosInvalidos("L é pequeno demais para o cobrimento e a bitola do tirante.")


def calcular(cfg: Configuracao, ent: Entrada) -> Resultado:
    validar(cfg, ent)
    res = Resultado()
    _calcular_calice(cfg, ent, res)
    _calcular_consolo(cfg, ent, res)
    if res.as_costura is not None:
        res.as_vs = res.as_vss / 4.0 + res.as_costura
    _verificar_alertas(ent, res)
    return res


def _calcular_calice(cfg: Configuracao, ent: Entrada, res: Resultado) -> None:
    hp = 0.01 * ent.altura_pilar  # m
    k = res.k = ent.momento / (ent.axial * hp) if ent.axial else math.inf

    # Pequena excentricidade, transição linear e grande excentricidade
    if k <= 0.15:
        res.l_emb = 1.5 * hp
        res.d_a = res.l_emb / 6.0
        res.e_nb = 0.0
        res.atrito = 0.0 if cfg.interface == LISA else 0.3
    elif k < 2.0:
        res.l_emb = hp / 1.85 * (0.5 * k + 2.7)
        res.d_a = res.l_emb * (0.172 - 0.036 * k)
        res.e_nb = hp / 1.85 * (0.25 * k - 0.0375)
        if cfg.interface == LISA:
            res.atrito = 0.3 / 1.85 * (k - 0.15)
        else:
            res.atrito = 0.05 / 1.85 * (6.0 * k + 10.2)
    else:
        res.l_emb = 2.0 * hp
        res.d_a = res.l_emb / 10.0
        res.e_nb = 0.25 * hp
        res.atrito = 0.3 if cfg.interface == LISA else 0.6

    mu = res.atrito
    md = GAMA_F * ent.momento
    nd = GAMA_F * ent.axial
    vd = GAMA_F * ent.transversal

    # O equilíbrio usa sempre e_nb = hp/4 e d_a = l_emb/10, como no original
    y = (0.1 * res.l_emb - 0.75 * mu * hp) / (1.0 + mu**2)
    res.h_sfd = (md - nd * (0.25 * hp + mu * y) + vd * (res.l_emb - y)) / (
        0.8 * res.l_emb + mu * hp
    )
    res.n_bd = (nd - mu * vd) / (1.0 + mu**2)
    res.as_vss = 5.0 * res.n_bd / cfg.fyd
    res.as_hs = 0.0015 * ent.altura_calice * ent.colarinho

    # Tensão de contato em 0,2 l_emb, com largura do pilar igual a hp
    tensao = 0.001 * res.h_sfd / (0.2 * res.l_emb * hp)
    if tensao > 0.4 * cfg.fcd:
        res.mensagens.append(
            "Aumentar a resistência do concreto, armadura horizontal principal "
            "(As,hp) não calculada!"
        )
    else:
        res.mensagens.append("OK! Verificada a tensão de contato!")
        res.as_hp = 10.0 * res.h_sfd / (2.0 * cfg.fyd)


def _calcular_consolo(cfg: Configuracao, ent: Entrada, res: Resultado) -> None:
    """Cada parede longitudinal trabalha como consolo sob metade de Hsfd."""
    forca = cfg.gama_n * res.h_sfd / 2.0
    a = ent.comprimento - 100.0 * res.d_a
    relacao = a / ent.altura_util
    if relacao >= 1.0:
        res.mensagens.append("Não é considerado consolo! Dimensionar conforme NBR 6118.")
    elif relacao > 0.5:
        res.mensagens.append("Cálculo como consolo curto!")
        _consolo_curto(cfg, ent, res, forca, a)
    else:
        res.mensagens.append("Cálculo como consolo muito curto!")
        _consolo_muito_curto(cfg, ent, res, forca)


def _desconto_tirante(cfg: Configuracao) -> float:
    """Distância da borda ao eixo de ancoragem do tirante, cm."""
    return cfg.cobrimento + cfg.bitola / 10.0 + 2.0


def _tirante_minimo(cfg: Configuracao, ent: Entrada) -> float:
    return 0.04 * ent.colarinho * ent.altura_util * cfg.fck / cfg.fyk


def _consolo_curto(
    cfg: Configuracao, ent: Entrada, res: Resultado, forca: float, a: float
) -> None:
    b, d = ent.colarinho, ent.altura_util
    horizontal = 0.8 * forca
    apoio = ent.comprimento - _desconto_tirante(cfg) - a
    meia_biela = apoio - 0.8 * ent.d_linha  # d' (H/F), com H = 0,8 F

    if meia_biela <= 0:
        # Com força positiva, a tensão sai negativa e sempre "passa" no original
        res.alertas.append(
            "A biela do consolo ficou com largura nula ou negativa "
            f"({2 * meia_biela:.2f} cm), portanto a compressão na biela NÃO foi "
            "verificada. Reveja d', cobrimento, bitola do tirante ou geometria."
        )
    if meia_biela != 0:
        seno = math.sin(math.atan(d / (apoio + a)))
        if 10.0 * (forca / seno) / (2.0 * meia_biela * seno * b) > cfg.fcd:
            res.mensagens.append(
                "Tensão solicitante maior que a resistente! Redimensionar!"
            )
            return

    minimo = _tirante_minimo(cfg, ent)
    as_sv = (0.1 + a / d) * (10.0 * forca / cfg.fyd)
    res.as_vp = max(as_sv + 10.0 * horizontal / cfg.fyd, minimo)
    res.as_costura = 0.4 * (2.0 / 3.0) * max(as_sv, minimo)


def _consolo_muito_curto(
    cfg: Configuracao, ent: Entrada, res: Resultado, forca: float
) -> None:
    b, d = ent.colarinho, ent.altura_util
    mu = 1.4 if cfg.fase == 1 else 1.0
    as_sv = 8.0 * forca / (cfg.fyd * mu)
    as_tirante = as_sv + 10.0 * 0.8 * forca / cfg.fyd

    tensao = 10.0 * forca / (b * ent.altura_calice)
    resistente = 3.0 + 0.9 * as_tirante / (b * d) * cfg.fyd
    if resistente > 0.27 * (1.0 - cfg.fck / 250.0) * cfg.fcd:
        res.mensagens.append("Aumentar a resistência do concreto ou redimensionar!")
        return
    if tensao >= min(resistente, 8.0):
        res.mensagens.append(
            "Redimensionar a cálice ou aumentar resistência do concreto!"
        )
        return

    res.as_vp = max(as_tirante, _tirante_minimo(cfg, ent))
    res.as_costura = max(as_sv / 3.0, 0.0015 * b * d)


def _verificar_alertas(ent: Entrada, res: Resultado) -> None:
    necessario = 100.0 * res.l_emb
    if ent.comprimento < necessario - 1e-9:
        res.alertas.append(
            f"O comprimento do cálice (L = {ent.comprimento:.2f} cm) é menor que o "
            f"comprimento de embutimento calculado ({necessario:.2f} cm)."
        )
    if res.h_sfd <= 0:
        res.alertas.append(
            "Hsfd resultou nulo ou negativo: a força axial equilibra o momento. "
            "As,hp não é exigida pelo cálculo; adotar armadura mínima."
        )
    if res.n_bd < 0:
        res.alertas.append(
            "Nbd resultou negativo; a parcela de As,vs que depende dele não é válida."
        )


def quantidade_barras(area: float, bitola: float) -> int:
    """Número de barras de `bitola` (mm) que cobre `area` (cm²)."""
    return max(0, math.ceil(area / (math.pi / 4.0 * (bitola / 10.0) ** 2)))
