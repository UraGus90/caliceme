# SPDX-FileCopyrightText: 2018-2026 Gustavo Guimarães Cruz
# SPDX-License-Identifier: GPL-3.0-only
"""Abre o CaliceMe com dois cliques, sem janela de console."""

import ctypes
import sys

try:
    from caliceme.interface import main
except ModuleNotFoundError as erro:
    ctypes.windll.user32.MessageBoxW(
        None,
        f"Falta o módulo {erro.name}. Instale com:\n\n"
        "python -m pip install -r requirements.txt",
        "CaliceMe",
        0x10,
    )
    sys.exit(1)

if __name__ == "__main__":
    main()
