# SPDX-FileCopyrightText: 2018-2026 Gustavo Guimarães Cruz
# SPDX-License-Identifier: GPL-3.0-only
"""Desenho do detalhamento em DXF (unidade: cm, escala natural)."""

from __future__ import annotations

import math
from pathlib import Path

import ezdxf
from ezdxf.enums import TextEntityAlignment as Al

from caliceme import __version__
from caliceme.calculo import Configuracao, Entrada
from caliceme.detalhamento import Detalhamento, Posicao
from caliceme.relatorio import numero as n

CAMADAS = {  # nome: (cor, espessura em 1/100 mm, tipo de linha)
    "CAL_FORMA": (7, 35, "CONTINUOUS"),
    "CAL_PILAR": (8, 25, "CONTINUOUS"),
    "CAL_PROJECAO": (9, 13, "DASHED"),
    "CAL_VERTICAL": (1, 50, "CONTINUOUS"),
    "CAL_ESTRIBO": (5, 35, "CONTINUOUS"),
    "CAL_COTA": (3, 13, "CONTINUOUS"),
    "CAL_TEXTO": (2, 18, "CONTINUOUS"),
    "CAL_TABELA": (8, 13, "CONTINUOUS"),
}


def _unicas(posicoes) -> list[Posicao]:
    return sorted({p.numero: p for p in posicoes}.values(), key=lambda p: p.numero)


class _Prancha:
    def __init__(self, cfg: Configuracao, ent: Entrada, det: Detalhamento):
        self.cfg, self.ent, self.det = cfg, ent, det
        self.h, self.b, self.c = ent.altura_calice, det.largura, ent.colarinho
        maior = max(self.h, self.b, ent.comprimento + det.altura_fundacao)
        self.escala = 20 if maior <= 160 else 25 if maior <= 250 else 50
        self.t = 0.2 * self.escala  # texto de 2 mm no papel
        self.aba = 0.25 * self.h
        self.doc = ezdxf.new("R2010", setup=["linetypes"])
        self.doc.units = ezdxf.units.CM
        self.doc.header["$LTSCALE"] = self.escala / 2.0
        self.doc.styles.new("CALICE", dxfattribs={"font": "arial.ttf"})
        for nome, (cor, peso, linha) in CAMADAS.items():
            self.doc.layers.add(nome, color=cor, lineweight=peso, linetype=linha)
        estilo = self.doc.dimstyles.new("CALICE")
        t = self.t
        for chave, valor in dict(
            dimtxsty="CALICE", dimtxt=t, dimasz=0.6 * t, dimexe=0.5 * t, dimexo=0.5 * t,
            dimgap=0.35 * t, dimtad=1, dimtih=0, dimtoh=0, dimdec=1, dimzin=8,
            dimdsep=ord(","), dimtsz=0.4 * t, dimclrd=3, dimclre=3, dimclrt=2, dimtofl=1,
        ).items():
            estilo.dxf.set(chave, valor)
        self.m = self.doc.modelspace()

    # Primitivas -----------------------------------------------------------

    def linha(self, *pontos, camada="CAL_FORMA", fechada=False):
        self.m.add_lwpolyline(pontos, close=fechada, dxfattribs={"layer": camada})

    def ret(self, x, y, w, h, camada="CAL_FORMA"):
        self.linha((x, y), (x + w, y), (x + w, y + h), (x, y + h), camada=camada, fechada=True)

    def texto(self, x, y, s, alt=1.0, al=Al.LEFT, camada="CAL_TEXTO", giro=0):
        self.m.add_text(
            s, height=self.t * alt, rotation=giro,
            dxfattribs={"layer": camada, "style": "CALICE"},
        ).set_placement((x, y), align=al)

    def cota(self, p1, p2, base, vertical=False):
        if abs(p2[1] - p1[1] if vertical else p2[0] - p1[0]) < 1e-6:
            return
        self.m.add_linear_dim(
            base=base, p1=p1, p2=p2, angle=90 if vertical else 0,
            dimstyle="CALICE", dxfattribs={"layer": "CAL_COTA"},
        ).render()

    def barra(self, x, y, bitola):
        r = bitola / 20.0
        self.m.add_circle((x, y), r, dxfattribs={"layer": "CAL_VERTICAL"})
        h = self.m.add_hatch(color=256, dxfattribs={"layer": "CAL_VERTICAL"})
        h.paths.add_edge_path().add_arc((x, y), r, 0, 360)

    def chamada(self, alvo, texto_em, s, direita=True):
        """Linha de chamada com o texto apoiado no trecho horizontal."""
        x, y = texto_em
        fim = x + (1 if direita else -1) * self.t * 0.8
        self.linha(alvo, (x, y), (fim, y), camada="CAL_COTA")
        self.m.add_circle(alvo, 0.12 * self.t, dxfattribs={"layer": "CAL_COTA"})
        self.texto(fim + (0.3 if direita else -0.3) * self.t, y, s,
                   al=Al.MIDDLE_LEFT if direita else Al.MIDDLE_RIGHT)

    def titulo(self, x, y, s):
        self.texto(x, y, s, 1.6, Al.MIDDLE_CENTER)
        self.texto(x, y - 2.2 * self.t, f"ESCALA 1:{self.escala}", 0.9, Al.MIDDLE_CENTER)

    @staticmethod
    def rotulo(pos: Posicao, prefixo="", passo: float | None = None) -> str:
        s = f"{prefixo}N{pos.numero} Ø{n(pos.bitola)}"
        return s + (f" c/{n(passo, 1)}" if passo else "")

    # Vistas ---------------------------------------------------------------

    def forma_planta(self, ox, oy):
        e, h, b, c, t = self.ent, self.h, self.b, self.c, self.t
        self.ret(ox, oy, h, b)
        self.ret(ox + c, oy + c, h - 2 * c, b - 2 * c)
        k = c + e.folga
        self.ret(ox + k, oy + k, e.altura_pilar, e.largura_pilar, "CAL_PILAR")
        self.texto(ox + h / 2, oy + b / 2, "PILAR", al=Al.MIDDLE_CENTER)
        xs = (0, c, k, h - k, h - c, h)
        ys = (0, c, k, b - k, b - c, b)
        y1, y2 = oy - 4 * t, oy - 7 * t
        for i, j in zip(xs, xs[1:]):
            self.cota((ox + i, oy), (ox + j, oy), (ox, y1))
        self.cota((ox, oy), (ox + h, oy), (ox, y2))
        x1, x2 = ox - 4 * t, ox - 7 * t
        for i, j in zip(ys, ys[1:]):
            self.cota((ox, oy + i), (ox, oy + j), (x1, oy), True)
        self.cota((ox, oy), (ox, oy + b), (x2, oy), True)
        self.titulo(ox + h / 2, oy - 11 * t, "FORMA: PLANTA")

    def _perfil(self, ox, oy, lado):
        """Contorno do colarinho e da fundação; oy é o topo do colarinho."""
        L, hf, aba = self.ent.comprimento, self.det.altura_fundacao, self.aba
        y, f = oy - L, oy - L - hf
        self.linha((ox - aba, y), (ox, y), (ox, oy), (ox + lado, oy), (ox + lado, y),
                   (ox + lado + aba, y))
        self.linha((ox - aba, f), (ox + lado + aba, f))
        d = 1.2 * self.t
        for x in (ox - aba, ox + lado + aba):  # linha de interrupção
            meio = (y + f) / 2
            self.linha((x, y + d), (x, meio + d), (x - d, meio + d / 3),
                       (x + d, meio - d / 3), (x, meio - d), (x, f - d), camada="CAL_COTA")

    def forma_corte(self, ox, oy):
        e, h, c, t = self.ent, self.h, self.c, self.t
        L, h2, hf = e.comprimento, e.embutimento_base, self.det.altura_fundacao
        self._perfil(ox, oy, h)
        f = oy - L - h2
        self.linha((ox + c, oy), (ox + c, f), (ox + h - c, f), (ox + h - c, oy))
        k = c + e.folga
        sobe = 5 * t
        self.linha((ox + k, oy + sobe), (ox + k, f), (ox + h - k, f), (ox + h - k, oy + sobe),
                   camada="CAL_PILAR")
        self.texto(ox + h / 2, oy - L / 2, "PILAR", al=Al.MIDDLE_CENTER)
        xd = ox + h + self.aba + 4 * t
        base = oy - L - hf
        self.cota((ox + h, oy), (ox + h + self.aba, oy - L), (xd, oy), True)
        self.cota((ox + h + self.aba, oy - L), (ox + h + self.aba, base), (xd, oy), True)
        if h2:
            self.cota((ox + c, oy - L), (ox + c, f), (ox + c - 3 * t, oy), True)
        y1 = base - 4 * t
        for i, j in zip((0, c, h - c), (c, h - c, h)):
            self.cota((ox + i, base), (ox + j, base), (ox, y1))
        self.titulo(ox + h / 2, base - 11 * t, "FORMA: CORTE")

    def _estribo(self, x, y, w, h, bitola):
        """Retângulo no eixo da barra, com cantos dobrados."""
        r = 2.0 * bitola / 10.0  # mandril de 3 Ø, no eixo
        k = math.tan(math.pi / 8)
        pts = [
            (x + r, y, 0), (x + w - r, y, k), (x + w, y + r, 0), (x + w, y + h - r, k),
            (x + w - r, y + h, 0), (x + r, y + h, k), (x, y + h - r, 0), (x, y + r, k),
        ]
        self.m.add_lwpolyline(pts, format="xyb", close=True,
                              dxfattribs={"layer": "CAL_ESTRIBO"})

    def armacao_planta(self, ox, oy):
        d, h, b, c, t = self.det, self.h, self.b, self.c, self.t
        self.ret(ox, oy, h, b)
        self.ret(ox + c, oy + c, h - 2 * c, b - 2 * c)
        fi = d.principal_longitudinal.bitola
        q = self.cfg.cobrimento + fi / 20.0
        for y in (0, b - c):
            self._estribo(ox + q, oy + y + q, h - 2 * q, c - 2 * q, fi)
        for x in (0, h - c):
            self._estribo(ox + x + q, oy + q, c - 2 * q, b - 2 * q, fi)

        borda = (c - d.tirante.b) / 2.0
        p1, p2 = borda + d.tirante.bitola / 20.0, borda + d.costura.bitola / 20.0
        for y0 in (0, b - c):
            for x in d.x_tirante:
                for xx in (x, h - x):
                    for y in (p1, c - p1):
                        self.barra(ox + xx, oy + y0 + y, d.tirante.bitola)
            for x in d.x_costura:
                for y in (p2, c - p2):
                    self.barra(ox + x, oy + y0 + y, d.costura.bitola)
        for x0 in (0, h - c):
            for y in d.y_costura:
                for x in (p2, c - p2):
                    self.barra(ox + x0 + x, oy + y, d.costura.bitola)

        nt = len(d.x_tirante)
        self.chamada((ox + d.x_tirante[0], oy + b - p1), (ox - 3 * t, oy + b + 3 * t),
                     self.rotulo(d.tirante, f"4x{nt} "), False)
        if d.x_costura:
            meio = d.x_costura[len(d.x_costura) // 2]
            passo = (h - 2 * d.x_tirante[-1]) / (len(d.x_costura) + 1)
            self.chamada((ox + meio, oy + b - p2), (ox + meio + 3 * t, oy + b + 3 * t),
                         self.rotulo(d.costura, f"2x{len(d.x_costura)} ", passo))
        if d.y_costura:
            y = d.y_costura[len(d.y_costura) // 2]
            passo = (b - 2 * (c - p1)) / (len(d.y_costura) + 1)
            self.chamada((ox + h - p2, oy + y), (ox + h + 3 * t, oy + y + 2 * t),
                         self.rotulo(d.costura, f"2x{len(d.y_costura)} ", passo))
        longos = "/".join(f"N{p.numero}" for p in _unicas(
            (d.principal_longitudinal, d.secundario_longitudinal)))
        curtos = "/".join(f"N{p.numero}" for p in _unicas(
            (d.principal_transversal, d.secundario_transversal)))
        self.chamada((ox + h * 0.62, oy + q), (ox + h * 0.62 + 3 * t, oy - 3 * t),
                     f"2 {longos} por nível")
        self.chamada((ox + q, oy + b * 0.4), (ox - 3 * t, oy + b * 0.4 - 2 * t),
                     f"2 {curtos} por nível", False)
        self.titulo(ox + h / 2, oy - 8 * t, "ARMAÇÃO: PLANTA")

    def armacao_parede(self, ox, oy, lado, longitudinal: bool):
        d, c, t, e = self.det, self.c, self.t, self.ent
        cob, L = self.cfg.cobrimento, e.comprimento
        self._perfil(ox, oy, lado)
        borda = (c - d.tirante.b) / 2.0
        if longitudinal:
            tir = [*d.x_tirante, *(lado - x for x in d.x_tirante)]
            cost = d.x_costura
            princ, sec = d.principal_longitudinal, d.secundario_longitudinal
        else:
            p = borda + d.tirante.bitola / 20.0
            tir = [p, c - p, lado - p, lado - c + p]
            cost = d.y_costura
            princ, sec = d.principal_transversal, d.secundario_transversal
        pe_y = oy - cob - d.tirante.a
        for x, pos in [*((x, d.tirante) for x in tir), *((x, d.costura) for x in cost)]:
            s = 1 if x < lado / 2 else -1
            self.linha((ox + x, oy - cob), (ox + x, pe_y), (ox + x + s * pos.dobra, pe_y),
                       camada="CAL_VERTICAL")
        for z in (*d.niveis_principais, *d.niveis_secundarios):
            self.linha((ox + cob, oy - z), (ox + lado - cob, oy - z), camada="CAL_ESTRIBO")

        # Faixas de estribos, à esquerda
        xe = ox - self.aba - 3 * t
        np_, ns = len(d.niveis_principais), len(d.niveis_secundarios)
        z1, zp, zs = d.niveis_principais[0], d.niveis_principais[-1], d.niveis_secundarios[-1]
        self.cota((ox, oy - z1), (ox, oy - zp), (xe, oy), True)
        self.cota((ox, oy - zp), (ox, oy - zs), (xe, oy), True)
        for z, qtd, pos, passo in (
            ((z1 + zp) / 2, np_, princ, (zp - z1) / (np_ - 1)),
            ((zp + zs) / 2, ns, sec, (zs - zp) / ns),
        ):
            self.texto(xe - 3 * t, oy - z, self.rotulo(pos, f"2x{qtd} ", passo),
                       al=Al.MIDDLE_RIGHT)
        # Verticais, acima
        self.chamada((ox + tir[0], oy - cob), (ox + tir[0] - 2 * t, oy + 3 * t),
                     self.rotulo(d.tirante), False)
        if cost:
            x = cost[len(cost) // 2]
            self.chamada((ox + x, oy - cob), (ox + x + 2 * t, oy + 3 * t), self.rotulo(d.costura))
        xd = ox + lado + self.aba + 4 * t
        base = oy - L - d.altura_fundacao
        self.cota((ox + lado, oy), (ox + lado + self.aba, oy - L), (xd, oy), True)
        self.cota((ox + lado + self.aba, oy - L), (ox + lado + self.aba, pe_y), (xd, oy), True)
        nome = "PAREDE LONGITUDINAL (x2)" if longitudinal else "PAREDE TRANSVERSAL (x2)"
        self.titulo(ox + lado / 2, base - 5 * t, f"ARMAÇÃO: {nome}")

    def dobramento(self, ox, oy) -> float:
        """Desenha cada posição e devolve a cota inferior usada."""
        t = self.t
        self.texto(ox, oy, "DOBRAMENTO (medidas externas em cm)", 1.3)
        y = oy - 4 * t
        for p in _unicas(self.det.posicoes):
            self.texto(ox, y, f"{p.quantidade} N{p.numero} Ø{n(p.bitola)} C={p.comprimento}")
            w, h = min(p.a, 30 * t), 2.6 * t  # croqui sem escala
            y0 = y - 1.8 * t - h
            if p.forma == "U":  # deitado, com o topo à esquerda
                pe = 2 * t
                self.linha((ox + w, y0 - pe), (ox + w, y0), (ox, y0), (ox, y0 + h),
                           (ox + w, y0 + h), (ox + w, y0 + h + pe), camada="CAL_VERTICAL")
                self.texto(ox + w + 0.6 * t, y0 - pe, f"2x {n(p.dobra, 1)}", al=Al.MIDDLE_LEFT)
                baixo = y0 - pe
            else:
                self.ret(ox, y0, w, h, "CAL_ESTRIBO")
                self.linha((ox, y0 + h - t), (ox + t, y0 + h - 1.8 * t), camada="CAL_ESTRIBO")
                self.linha((ox + t, y0 + h), (ox + 1.8 * t, y0 + h - t), camada="CAL_ESTRIBO")
                self.texto(ox + w + 0.6 * t, y0 + h / 2,
                           f"{n(p.b, 1)}   ganchos 2x {n(p.dobra, 1)}", al=Al.MIDDLE_LEFT)
                baixo = y0
            self.texto(ox + w / 2, y0 - 0.4 * t, n(p.a, 1), al=Al.TOP_CENTER)
            if p.forma == "U":
                self.texto(ox - 0.5 * t, y0 + h / 2, n(p.b, 1), al=Al.MIDDLE_RIGHT)
            y = baixo - 4 * t
        return y

    def tabela(self, ox, oy) -> float:
        t = self.t
        colunas = [("POS.", 5), ("Ø (mm)", 7), ("QUANT.", 7), ("C (cm)", 7),
                   ("TOTAL (m)", 9), ("PESO (kg)", 9)]
        larguras = [v * t for _, v in colunas]
        ps = _unicas(self.det.posicoes)
        linhas = [[c for c, _ in colunas]] + [
            [f"N{p.numero}", n(p.bitola), str(p.quantidade), str(p.comprimento),
             f"{p.total_m:.2f}".replace(".", ","), f"{p.peso:.1f}".replace(".", ",")]
            for p in ps
        ]
        total = f"{sum(p.peso for p in ps):.1f}".replace(".", ",")
        linhas.append(["", "", "", "", "TOTAL", total])
        self.texto(ox, oy, f"LISTA DE AÇO CA-{self.cfg.fyk / 10:.0f} (sem perdas)", 1.3)
        y, alt = oy - 1.5 * t, 2.2 * t
        for valores in linhas:
            x = ox
            for valor, w in zip(valores, larguras):
                self.ret(x, y - alt, w, alt, "CAL_TABELA")
                self.texto(x + w / 2, y - alt / 2, valor, al=Al.MIDDLE_CENTER)
                x += w
            y -= alt
        return y - 4 * t

    def notas(self, ox, oy):
        c, d, e = self.cfg, self.det, self.ent
        notas = [
            f"Medidas em cm e bitolas em mm. Gerado pelo CaliceMe {__version__}, NBR 9062:2017.",
            f"fck: cálice {n(c.fck)}, enchimento {n(c.fck_enchimento)}, pilar "
            f"{n(c.fck_pilar)} MPa. Cobrimento {n(c.cobrimento)} cm.",
            f"Ações características: Mk = {n(e.momento)} kNm, Nk = {n(e.axial)} kN, "
            f"Vk = {n(e.transversal)} kN.",
            f"Interface {c.interface.lower()} entre pilar e cálice em todo o embutimento "
            f"de {n(e.embutimento)} cm.",
            f"Fundação esquemática. Altura mínima de {n(d.altura_fundacao)} cm para ancorar "
            "as barras verticais; dimensionar à parte, com punção.",
            f"Ancoragem de {n(d.ancoragem)} cm (NBR 6118), supondo fundação com o fck do cálice.",
            "Armação simétrica, com tirante (N1) em alça nos quatro cantos.",
            "Conferir a ancoragem do tirante no topo (7.3.3.4) e a interferência entre barras.",
            "Prever ajuste de nível sob o pilar (7.7.5.3), não representado.",
        ]
        self.texto(ox, oy, "NOTAS", 1.3)
        for i, nota in enumerate(notas, 1):
            self.texto(ox, oy - (1 + 1.9 * i) * self.t, f"{i}. {nota}")

    def montar(self):
        t, h, b = self.t, self.h, self.b
        alt = self.ent.comprimento + self.det.altura_fundacao
        vao = 2 * self.aba
        # Linha de cima: formas e planta de armação. Linha de baixo: paredes.
        x2 = h + vao / 2 + 22 * t
        x3 = x2 + h + vao / 2 + 34 * t
        self.forma_planta(0, 0)
        self.forma_corte(x2, b)
        self.armacao_planta(x3, 0)
        topo2 = min(0, b - alt) - 24 * t
        x1 = self.aba + 10 * t
        self.armacao_parede(x1, topo2, h, True)
        xt = x1 + h + vao + 32 * t
        self.armacao_parede(xt, topo2, b, False)
        xq = max(x3 + h + 24 * t, xt + b + self.aba + 14 * t)
        y = self.dobramento(xq, b)
        y = self.tabela(xq, y)
        self.notas(xq, y)


def gerar(cfg: Configuracao, ent: Entrada, det: Detalhamento):
    prancha = _Prancha(cfg, ent, det)
    prancha.montar()
    return prancha.doc


def salvar(caminho: str | Path, cfg: Configuracao, ent: Entrada, det: Detalhamento) -> None:
    gerar(cfg, ent, det).saveas(caminho)
