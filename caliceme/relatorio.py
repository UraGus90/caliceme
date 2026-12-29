# SPDX-FileCopyrightText: 2018-2026 Gustavo Guimarães Cruz
# SPDX-License-Identifier: GPL-3.0-only
"""Relatório do cálculo em texto ou RTF."""

from __future__ import annotations

from pathlib import Path

from caliceme import __version__
from caliceme.calculo import (
    AVISO, BITOLAS, FALHA, GAMA_F, OK,
    Configuracao, Entrada, Resultado, quantidade_barras,
)

ROTULOS = {OK: "ATENDE", AVISO: "ATENÇÃO", FALHA: "NÃO ATENDE"}


def numero(valor: float, casas: int | None = None) -> str:
    """Formata com vírgula decimal e sem zeros sobrando."""
    if casas is not None:
        valor = round(valor, casas)
    return f"{valor + 0.0:.15g}".replace(".", ",")


def armaduras(res: Resultado) -> list[tuple[str, str, float | None]]:
    """Nome, símbolo e área de cada armadura, por parede."""
    return [
        ("Vertical principal", "As,vp", res.as_vp),
        ("Vertical secundária", "As,vs", res.as_vs),
        ("Horizontal principal", "As,hp", res.as_hp),
        ("Horizontal secundária", "As,hs", res.as_hs),
    ]


def gerar_texto(cfg: Configuracao, ent: Entrada, res: Resultado) -> str:
    n = numero
    situacao = "ATENDE" if res.atende else "NÃO ATENDE"
    linhas = [
        f"CaliceMe {__version__}",
        "Cálculo de cálice com colarinho, interface lisa ou rugosa (NBR 9062:2017)",
        "",
        f"SITUAÇÃO: {situacao} às verificações realizadas",
        "",
        "GEOMETRIA (cm)",
        f"Pilar: hp = {n(ent.altura_pilar)}; bp = {n(ent.largura_pilar)}",
        f"Colarinho: L = {n(ent.comprimento)}; C = {n(ent.colarinho)}; "
        f"f = {n(ent.folga)}; H = {n(ent.altura_calice)}; d' = {n(ent.d_linha)}",
        f"Embutimento na fundação: h2 = {n(ent.embutimento_base)}",
        "",
        "AÇÕES CARACTERÍSTICAS",
        f"Mk = {n(ent.momento)} kNm; Nk = {n(ent.axial)} kN; "
        f"Vk = {n(ent.transversal)} kN; γf = {n(GAMA_F)} em todas as ações",
        "",
        "MATERIAIS E CRITÉRIOS",
        f"fck (MPa): cálice {n(cfg.fck)}; enchimento {n(cfg.fck_enchimento)}; "
        f"pilar {n(cfg.fck_pilar)}",
        f"fyk = {n(cfg.fyk)} MPa; fyd adotado = {n(cfg.fyd, 1)} MPa",
        f"γc = {n(cfg.gama_c)}; γs = {n(cfg.gama_s)}; γn = {n(cfg.gama_n)}",
        f"Interface {cfg.interface.lower()}; junta com a fundação μ = {n(cfg.mu_junta)}",
        f"Cobrimento = {n(cfg.cobrimento)} cm; tirante Ø {n(cfg.bitola)} mm",
        f"Hd/Fd = {n(cfg.fracao_h)}; α = {n(cfg.alfa)}",
        "",
        "RESULTADOS",
        f"Embutimento: mínimo {n(res.l_emb_min, 2)} cm; adotado {n(ent.embutimento)} cm",
        f"Excentricidade enb = {n(res.e_nb, 2)} cm; posição a = {n(res.a, 2)} cm",
        f"Coeficiente de atrito μ = {n(res.atrito, 3)}",
        f"Hsfd = {n(res.h_sfd, 2)} kN; Nbd = {n(res.n_bd, 2)} kN",
        f"Força por parede longitudinal γn·Hsfd/2 = {n(res.forca_parede, 2)} kN",
        f"Relação a/d = {n(res.relacao_ad, 3)}",
        "",
        "VERIFICAÇÕES",
        *(f"[{ROTULOS[v.situacao]}] {v.texto} (item {v.item})" for v in res.verificacoes),
        "",
        "ARMADURAS POR PAREDE",
    ]
    for nome, simbolo, area in armaduras(res):
        if area is None:
            linhas.append(f"{nome} ({simbolo}): NÃO CALCULADA, ver verificações")
            continue
        linhas.append(f"{nome} ({simbolo}): {n(area, 2)} cm²")
        linhas.append(
            "    " + "; ".join(f"{quantidade_barras(area, b)} Ø {n(b)}" for b in BITOLAS)
        )
    linhas += [
        "",
        f"As,vs inclui 1/4 da armadura de suspensão ({n(res.as_suspensao, 2)} cm² no total).",
        "Não verificados: punção e flexão da fundação, ancoragens, fissuração, "
        "situações transitórias e combinações com força axial favorável reduzida.",
    ]
    return "\n".join(linhas) + "\n"


def texto_para_rtf(texto: str) -> str:
    partes = []
    for c in texto:
        if c == "\n":
            partes.append("\\par\n")
        elif c in "\\{}":
            partes.append("\\" + c)
        elif ord(c) < 128:
            partes.append(c)
        else:
            partes.append(f"\\u{ord(c)}?")
    return (
        r"{\rtf1\ansi\deff0{\fonttbl{\f0 Calibri;}}\f0\fs22 " + "".join(partes) + "}"
    )


def salvar(caminho: str | Path, texto: str) -> None:
    caminho = Path(caminho)
    if caminho.suffix.lower() == ".rtf":
        caminho.write_text(texto_para_rtf(texto), encoding="ascii")
    else:
        caminho.write_text(texto, encoding="utf-8-sig")
