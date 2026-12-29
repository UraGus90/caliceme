# SPDX-FileCopyrightText: 2018-2026 Gustavo Guimarães Cruz
# SPDX-License-Identifier: GPL-3.0-only
"""Cores e folha de estilo, em versões clara e escura."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

RECURSOS = Path(__file__).parent / "recursos"


@dataclass(frozen=True)
class Tema:
    fundo: str
    painel: str
    campo: str
    borda: str
    texto: str
    suave: str  # texto secundário
    destaque: str
    destaque_forte: str
    sobre_destaque: str
    ok: str
    aviso: str
    falha: str
    # Desenho
    concreto: str
    enchimento: str
    pilar: str
    solo: str
    seta: str


CLARO = Tema(
    fundo="#f3f5f7", painel="#ffffff", campo="#ffffff", borda="#c5ccd6",
    texto="#1a212b", suave="#56606f", destaque="#33429b", destaque_forte="#27347f",
    sobre_destaque="#ffffff", ok="#1b7040", aviso="#8a5700", falha="#b3261e",
    concreto="#ccd2da", enchimento="#eed9a6", pilar="#717c8c", solo="#e6e9ed",
    seta="seta-clara.svg",
)
ESCURO = Tema(
    fundo="#14181e", painel="#1c2129", campo="#242b35", borda="#465061",
    texto="#e8ebf0", suave="#a5afbd", destaque="#a4b1ff", destaque_forte="#bfc8ff",
    sobre_destaque="#141a3a", ok="#76cf9a", aviso="#eab95c", falha="#ff9a90",
    concreto="#4b5564", enchimento="#80693a", pilar="#98a3b3", solo="#2a313b",
    seta="seta-escura.svg",
)


def estilo(t: Tema) -> str:
    seta = (RECURSOS / t.seta).as_posix()
    return f"""
    QWidget {{ background: {t.fundo}; color: {t.texto};
        font-family: "Segoe UI"; font-size: 10pt; }}
    QLabel, QCheckBox {{ background: transparent; }}
    #painel, #painel QWidget#conteudo, #rodape, #cartao {{ background: {t.painel}; }}
    #painel {{ border: none; border-right: 1px solid {t.borda}; }}
    #rodape {{ border-top: 1px solid {t.borda}; border-right: 1px solid {t.borda}; }}
    #cartao {{ border: 1px solid {t.borda}; border-radius: 8px; }}
    #titulo {{ font-size: 15pt; font-weight: 600; }}
    #secao {{ font-size: 11pt; font-weight: 600; }}
    #suave {{ color: {t.suave}; }}
    #erro {{ color: {t.falha}; }}
    #situacao {{ font-size: 13pt; font-weight: 600; }}
    QLineEdit, QComboBox {{ background: {t.campo}; border: 1px solid {t.borda};
        border-radius: 5px; padding: 5px 8px; min-height: 20px;
        selection-background-color: {t.destaque};
        selection-color: {t.sobre_destaque}; }}
    QLineEdit:focus, QComboBox:focus {{ border: 2px solid {t.destaque};
        padding: 4px 7px; }}
    QLineEdit[erro="true"], QComboBox[erro="true"] {{
        border: 2px solid {t.falha}; padding: 4px 7px; }}
    QComboBox::drop-down {{ border: none; width: 24px; }}
    QComboBox::down-arrow {{ image: url("{seta}"); width: 12px; height: 12px; }}
    QComboBox QAbstractItemView {{ background: {t.campo};
        border: 1px solid {t.borda}; selection-background-color: {t.destaque};
        selection-color: {t.sobre_destaque}; }}
    QPushButton {{ background: {t.painel}; border: 1px solid {t.borda};
        border-radius: 5px; padding: 6px 14px; }}
    QPushButton:hover {{ border-color: {t.destaque}; color: {t.destaque}; }}
    QPushButton:focus {{ border: 2px solid {t.destaque}; padding: 5px 13px; }}
    QPushButton:disabled {{ color: {t.suave}; background: {t.fundo}; }}
    #icone, #icone:focus {{ padding: 6px; }}
    #principal {{ background: {t.destaque}; color: {t.sobre_destaque};
        border: 2px solid {t.destaque}; font-weight: 600; padding: 8px 14px; }}
    #principal:hover, #principal:pressed {{ background: {t.destaque_forte};
        color: {t.sobre_destaque}; }}
    #principal:focus {{ border-color: {t.texto}; padding: 8px 14px; }}
    QScrollArea {{ border: none; }}
    QScrollBar:vertical {{ background: transparent; width: 12px; }}
    QScrollBar::handle:vertical {{ background: {t.borda}; border-radius: 4px;
        min-height: 30px; margin: 2px; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
    QTableWidget {{ background: {t.painel}; border: none; gridline-color: {t.borda}; }}
    QHeaderView {{ background: {t.painel}; border: none; }}
    QHeaderView::section {{ background: {t.painel}; color: {t.suave};
        border: none; border-bottom: 1px solid {t.borda}; padding: 0 5px; }}
    QTableWidget::item {{ padding: 5px; border-bottom: 1px solid {t.borda}; }}
    QToolTip {{ background: {t.campo}; color: {t.texto};
        border: 1px solid {t.borda}; padding: 4px; }}
    """
