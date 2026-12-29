#!/usr/bin/env python3
"""Ponto de entrada: python main.py gerar --entrada data/exemplo_transacoes.csv"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from relatorios_financeiros.cli import main

if __name__ == "__main__":
    sys.exit(main())
