"""Leitura de extratos em CSV ou Excel."""
from __future__ import annotations

from pathlib import Path

import pandas as pd


def read_transactions(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {path}")
    suffix = path.suffix.lower()
    if suffix == ".csv":
        # Extratos brasileiros costumam usar ';' e latin-1; tenta os dois.
        for sep, encoding in [(";", "utf-8-sig"), (",", "utf-8-sig"), (";", "latin-1")]:
            try:
                df = pd.read_csv(path, sep=sep, encoding=encoding, dtype=str)
                if df.shape[1] >= 3:
                    return df
            except (UnicodeDecodeError, pd.errors.ParserError):
                continue
        raise ValueError(f"Não foi possível ler o CSV: {path}")
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path, dtype=str)
    raise ValueError(f"Formato não suportado: {suffix}. Use .csv, .xlsx ou .xls.")
