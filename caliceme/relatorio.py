"""Relatório do cálculo, com o mesmo conteúdo do relatorio.rtf original."""

from __future__ import annotations

from pathlib import Path

from caliceme import __version__
from caliceme.calculo import BITOLAS, Configuracao, Entrada, Resultado, quantidade_barras


def numero(valor: float, casas: int | None = None) -> str:
    """Formata com vírgula decimal e sem zeros sobrando."""
    if casas is not None:
        valor = round(valor, casas)
    return f"{valor + 0.0:.15g}".replace(".", ",")


def _armadura(nome: str, area: float | None) -> list[str]:
    if area is None:
        return [f"{nome}: NÃO CALCULADA (ver avisos)"]
    if area <= 0:
        return [f"{nome}: não exigida pelo cálculo (ver avisos)"]
    linhas = [f"{nome}: {numero(area, 2)} cm²"]
    linhas += [f"    {quantidade_barras(area, b)} Ø {numero(b)}" for b in BITOLAS]
    return linhas


def gerar_texto(cfg: Configuracao, ent: Entrada, res: Resultado) -> str:
    linhas = [
        f"## CaliceMe versão {__version__} ##",
        "Cálculo de cálice de interface lisa e rugosa segundo a NBR 9062/17",
        "#######################################################",
        "PARÂMETROS ADOTADOS",
        "## Geometria ##",
        f"Interface: {cfg.interface}",
        f"Folga: {numero(ent.folga)} cm",
        f"Colarinho: {numero(ent.colarinho)} cm",
        f"Pilar: {numero(ent.altura_pilar)} cm",
        f"Altura do cálice: {numero(ent.altura_calice)} cm",
        f"Largura do cálice: {numero(ent.colarinho)} cm",
        f"Comprimento do cálice: {numero(ent.comprimento)} cm",
        f"d': {numero(ent.d_linha)} cm",
        "## Carregamentos ##",
        f"Momento: {numero(ent.momento)} kNm",
        f"Carga axial: {numero(ent.axial)} kN",
        f"Carga transversal: {numero(ent.transversal)} kN",
        "## Material ##",
        f"Escoamento do aço: {numero(cfg.fyk)} MPa",
        f"Concreto --> fck: {numero(cfg.fck)} MPa",
        f"Cobrimento: {numero(cfg.cobrimento)} cm",
        f"Coeficientes: γc = {numero(cfg.gama_c)}; γs = {numero(cfg.gama_s)}; "
        f"γn = {numero(cfg.gama_n)}",
        "##################",
        "AVISOS",
        *res.mensagens,
        *(f"ATENÇÃO: {alerta}" for alerta in res.alertas),
        "##################",
        "RESULTADOS",
        f"Comprimento de embutimento: {numero(100 * res.l_emb, 2)} cm",
        f"Excentricidade (enb): {numero(100 * res.e_nb, 2)} cm",
        f"Coeficiente de atrito: {numero(res.atrito, 3)}",
        f"Hsfd: {numero(res.h_sfd, 2)} kN",
        f"Nbd: {numero(res.n_bd, 2)} kN",
        "##################",
        "RESUMO DAS ARMADURAS",
        *_armadura("Armadura vertical principal (As,vp)", res.as_vp),
        *_armadura("Armadura vertical secundária (As,vs)", res.as_vs),
        *_armadura("Armadura horizontal principal (As,hp)", res.as_hp),
        *_armadura("Armadura horizontal secundária (As,hs)", res.as_hs),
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
