# SPDX-FileCopyrightText: 2018-2026 Gustavo Guimarães Cruz
# SPDX-License-Identifier: GPL-3.0-only
"""Planta e corte do cálice, desenhados em proporção com as medidas digitadas."""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QSizePolicy, QWidget

from caliceme.relatorio import numero
from caliceme.tema import CLARO, Tema

# Proporções usadas enquanto o campo está vazio
PADRAO = {
    "altura_pilar": 40.0, "largura_pilar": 40.0, "comprimento": 75.0,
    "embutimento_base": 0.0, "folga": 7.0, "colarinho": 18.0, "d_linha": 5.0,
}


class Desenho(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.tema: Tema = CLARO
        self.medidas: dict[str, float] = {}
        self.foco: str | None = None
        self.lemb_min: float | None = None
        self.setMinimumHeight(330)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAccessibleName("Planta e corte do cálice com as medidas informadas")

    def sizeHint(self) -> QSize:
        return QSize(760, 380)

    def atualizar(self, medidas: dict[str, float]) -> None:
        self.medidas = {k: v for k, v in medidas.items() if k in PADRAO}
        self.update()

    def destacar(self, chave: str | None) -> None:
        self.foco = chave
        self.update()

    # Auxiliares -----------------------------------------------------------

    def _m(self, chave: str) -> float:
        valor = self.medidas.get(chave, PADRAO[chave])
        minimo = 0.0 if chave in ("folga", "embutimento_base") else 0.1
        return valor if math.isfinite(valor) and valor >= minimo else PADRAO[chave]

    def _rotulo(self, chave: str, simbolo: str) -> str:
        if chave in self.medidas:
            return f"{simbolo} = {numero(self.medidas[chave], 2)}"
        return simbolo

    def _cor(self, chave: str | None) -> QColor:
        ativo = chave is not None and chave == self.foco
        return QColor(self.tema.destaque if ativo else self.tema.texto)

    def _texto(self, p, x, y, texto, cor, alinhar="centro") -> None:
        """Escreve com o meio da linha em y."""
        largura = QFontMetricsF(p.font()).horizontalAdvance(texto) + 4
        x0 = {"centro": x - largura / 2, "esquerda": x, "direita": x - largura}[alinhar]
        p.setPen(cor)
        p.drawText(QRectF(x0, y - 10, largura, 20), Qt.AlignmentFlag.AlignCenter, texto)

    def _seta(self, p, de: QPointF, para: QPointF, cor, tamanho=6.0) -> None:
        ang = math.atan2(para.y() - de.y(), para.x() - de.x())
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(cor)
        p.drawPolygon(QPolygonF([para] + [
            QPointF(
                para.x() - tamanho * math.cos(ang + s * 0.4),
                para.y() - tamanho * math.sin(ang + s * 0.4),
            ) for s in (1, -1)
        ]))

    def _cota(self, p, a: QPointF, b: QPointF, chave, texto, lado="fora") -> None:
        """Cota horizontal ou vertical; vãos curtos têm setas por fora."""
        cor = self._cor(chave)
        p.setPen(QPen(cor, 2.0 if chave and chave == self.foco else 1.0))
        horizontal = abs(a.y() - b.y()) < 0.01
        vao = abs(b.x() - a.x()) + abs(b.y() - a.y())
        u = QPointF(1, 0) if horizontal else QPointF(0, 1)
        if vao < 22:
            p.drawLine(a - u * 14, b + u * 14)
            self._seta(p, a - u * 14, a, cor)
            self._seta(p, b + u * 14, b, cor)
        else:
            p.drawLine(a, b)
            self._seta(p, b, a, cor)
            self._seta(p, a, b, cor)
        meio = (a + b) / 2
        if horizontal:
            if lado == "esquerda":
                # Fundo liso, para as linhas de chamada não cruzarem o texto
                largura = QFontMetricsF(p.font()).horizontalAdvance(texto) + 4
                p.fillRect(
                    QRectF(a.x() - 18 - largura, a.y() - 9, largura, 18),
                    QColor(self.tema.painel),
                )
                self._texto(p, a.x() - 18, a.y(), texto, cor, "direita")
            else:
                self._texto(p, meio.x(), a.y() - 11, texto, cor)
        else:
            sinal = -1 if lado == "esquerda" else 1
            self._texto(
                p, a.x() + sinal * 8, meio.y(), texto, cor,
                "direita" if sinal < 0 else "esquerda",
            )

    def _guia(self, p, x1, y1, x2, y2) -> None:
        p.setPen(QPen(QColor(self.tema.suave), 0.8, Qt.PenStyle.DotLine))
        p.drawLine(QPointF(x1, y1), QPointF(x2, y2))

    def _bloco(self, p, x, y, w, h, cor) -> None:
        p.setPen(QPen(QColor(self.tema.texto), 1.2))
        p.setBrush(QColor(cor))
        p.drawRect(QRectF(x, y, w, h))

    # Pintura --------------------------------------------------------------

    def paintEvent(self, _evento) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        fonte = QFont(self.font())
        fonte.setPointSizeF(9.0)
        p.setFont(fonte)
        meio = self.width() * 0.46
        self._planta(p, QRectF(0, 0, meio, self.height()))
        self._corte(p, QRectF(meio, 0, self.width() - meio, self.height()))

    def _titulo(self, p, area: QRectF, texto: str) -> None:
        self._texto(p, area.left() + 4, 12, texto, QColor(self.tema.suave), "esquerda")

    def _planta(self, p, area: QRectF) -> None:
        self._titulo(p, area, "Planta (cm)")
        hp, bp = self._m("altura_pilar"), self._m("largura_pilar")
        f, c = self._m("folga"), self._m("colarinho")
        hx, hy = hp + 2 * (f + c), bp + 2 * (f + c)
        esq, dir_, topo, base = 84.0, 80.0, 34.0, 84.0
        e = max(min(
            (area.width() - esq - dir_) / hx, (area.height() - topo - base) / hy
        ), 0.01)
        x = area.left() + esq + (area.width() - esq - dir_ - e * hx) / 2
        y = topo + (area.height() - topo - base - e * hy) / 2
        t = self.tema
        self._bloco(p, x, y, e * hx, e * hy, t.concreto)
        self._bloco(p, x + e * c, y + e * c, e * (hp + 2 * f), e * (bp + 2 * f), t.enchimento)
        px, py = x + e * (c + f), y + e * (c + f)
        self._bloco(p, px, py, e * hp, e * bp, t.pilar)

        fundo = y + e * hy
        l1, l2 = fundo + 32, fundo + 64
        self._guia(p, px, py + e * bp, px, l1 + 4)
        self._guia(p, px + e * hp, py + e * bp, px + e * hp, l1 + 4)
        self._guia(p, x + e * c, fundo - e * c, x + e * c, l1 + 4)
        self._guia(p, x, fundo, x, l2 + 4)
        self._guia(p, x + e * hx, fundo, x + e * hx, l2 + 4)
        self._cota(p, QPointF(px, l1), QPointF(px + e * hp, l1), "altura_pilar",
                   self._rotulo("altura_pilar", "hp"))
        self._cota(p, QPointF(x + e * c, l1), QPointF(px, l1), "folga",
                   self._rotulo("folga", "f"), "esquerda")
        completo = all(k in self.medidas for k in ("altura_pilar", "folga", "colarinho"))
        self._cota(p, QPointF(x, l2), QPointF(x + e * hx, l2), None,
                   f"H = {numero(hx, 2)}" if completo else "H")
        lado = x - 16
        self._guia(p, x, fundo, lado - 4, fundo)
        self._guia(p, x + e * c, fundo - e * c, lado - 4, fundo - e * c)
        self._cota(p, QPointF(lado, fundo - e * c), QPointF(lado, fundo), "colarinho",
                   self._rotulo("colarinho", "C"), "esquerda")
        lado = x + e * hx + 16
        self._guia(p, px + e * hp, py, lado + 4, py)
        self._guia(p, px + e * hp, py + e * bp, lado + 4, py + e * bp)
        self._cota(p, QPointF(lado, py), QPointF(lado, py + e * bp), "largura_pilar",
                   self._rotulo("largura_pilar", "bp"))

    def _corte(self, p, area: QRectF) -> None:
        self._titulo(p, area, "Corte no plano do momento (cm)")
        hp, f, c = self._m("altura_pilar"), self._m("folga"), self._m("colarinho")
        comp, h2, dl = self._m("comprimento"), self._m("embutimento_base"), self._m("d_linha")
        h = hp + 2 * (f + c)
        aba, leito = 0.22 * h, max(0.05 * comp, 2.0)
        bloco = h2 + leito + 0.22 * comp
        esq, dir_, topo, base = 78.0, 92.0, 122.0, 14.0
        e = max(min(
            (area.width() - esq - dir_) / (h + 2 * aba),
            (area.height() - topo - base) / (comp + bloco),
        ), 0.01)
        x = area.left() + esq + (area.width() - esq - dir_ - e * h) / 2
        y = topo + (area.height() - topo - base - e * (comp + bloco)) / 2
        t = self.tema
        solo = y + e * comp
        contorno = QPen(QColor(t.texto), 1.2)

        p.setPen(contorno)
        p.setBrush(QColor(t.concreto))
        fim = solo + e * bloco
        p.drawPolygon(QPolygonF([QPointF(*q) for q in (
            (x, y), (x + e * h, y), (x + e * h, solo), (x + e * (h + aba), solo),
            (x + e * (h + aba), fim), (x - e * aba, fim), (x - e * aba, solo), (x, solo),
        )]))
        self._bloco(p, x + e * c, y, e * (hp + 2 * f), e * (comp + h2 + leito), t.enchimento)
        px, topo_pilar = x + e * (c + f), y - 34
        self._bloco(p, px, topo_pilar, e * hp, e * (comp + h2) + 34, t.pilar)
        # Linha de interrupção no topo do pilar
        p.setPen(QPen(QColor(t.painel), 4))
        p.drawLine(QPointF(px - 1, topo_pilar), QPointF(px + e * hp + 1, topo_pilar))

        # Tirante, a d' da face tracionada
        xt = x + e * dl
        cor = self._cor("d_linha")
        p.setPen(QPen(QColor(t.falha), 2.2))
        p.drawLine(QPointF(xt, y + 5), QPointF(xt, solo + e * bloco * 0.7))
        yd = y - 14
        self._guia(p, x, y, x, yd - 4)
        self._guia(p, xt, y + 5, xt, yd - 4)
        self._cota(p, QPointF(x, yd), QPointF(xt, yd), "d_linha",
                   self._rotulo("d_linha", "d'"), "esquerda")

        # Cotas verticais
        lx = x + e * (h + aba) + 14
        self._guia(p, x + e * h, y, lx + 4, y)
        self._guia(p, x + e * (h + aba), solo, lx + 4, solo)
        self._cota(p, QPointF(lx, y), QPointF(lx, solo), "comprimento",
                   self._rotulo("comprimento", "L"))
        if h2 > 0:
            yb = solo + e * h2
            self._guia(p, px + e * hp, yb, lx + 4, yb)
            self._cota(p, QPointF(lx, solo), QPointF(lx, yb), "embutimento_base",
                       self._rotulo("embutimento_base", "h2"))
        if self.lemb_min is not None:
            falta = self.lemb_min > self._m("comprimento") + h2 + 1e-9
            cor_l = QColor(t.falha if falta else t.ok)
            yl = min(y + e * self.lemb_min, fim)
            xl = x - e * aba - 6
            p.setPen(QPen(cor_l, 1.6, Qt.PenStyle.DashLine))
            p.drawLine(QPointF(xl, yl), QPointF(px + e * hp, yl))
            self._texto(p, xl - 4, yl - 9, "Lemb mín", cor_l, "direita")
            self._texto(p, xl - 4, yl + 7, numero(self.lemb_min, 1), cor_l, "direita")

        # Ações no sentido considerado no cálculo
        cx = px + e * hp / 2
        cor = self._cor("axial")
        p.setPen(QPen(cor, 2))
        p.drawLine(QPointF(cx, topo_pilar - 40), QPointF(cx, topo_pilar - 8))
        self._seta(p, QPointF(cx, topo_pilar - 40), QPointF(cx, topo_pilar - 2), cor, 10)
        self._texto(p, cx, topo_pilar - 50, "Nk", cor)
        cor = self._cor("transversal")
        xv = px + e * hp + 6
        p.setPen(QPen(cor, 2))
        p.drawLine(QPointF(xv, topo_pilar + 12), QPointF(xv + 28, topo_pilar + 12))
        self._seta(p, QPointF(xv, topo_pilar + 12), QPointF(xv + 36, topo_pilar + 12), cor, 10)
        self._texto(p, xv + 40, topo_pilar + 12, "Vk", cor, "esquerda")
        cor = self._cor("momento")
        r = 26.0
        p.setPen(QPen(cor, 2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawArc(QRectF(cx - r, topo_pilar - 14 - r, 2 * r, 2 * r), 25 * 16, 130 * 16)
        ang = math.radians(12)
        ponta = QPointF(cx + r * math.cos(ang), topo_pilar - 14 - r * math.sin(ang))
        self._seta(p, ponta - QPointF(3, 10), ponta, cor, 10)
        self._texto(p, cx + r + 8, topo_pilar - 24, "Mk", cor, "esquerda")
