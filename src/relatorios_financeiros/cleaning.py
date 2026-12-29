"""Limpeza e padronização de transações financeiras."""
from __future__ import annotations

import re
import unicodedata

import pandas as pd

# Nomes de coluna aceitos na entrada (extratos bancários variam muito).
COLUMN_ALIASES = {
    "data": {"data", "date", "data_lancamento", "data lançamento", "dt"},
    "descricao": {"descricao", "descrição", "description", "historico", "histórico", "memo", "lancamento", "lançamento"},
    "valor": {"valor", "value", "amount", "montante", "quantia"},
}


def _normalize_name(name: str) -> str:
    text = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", "_", text.strip().lower())


def parse_valor(raw) -> float:
    """Converte valores como 'R$ 1.234,56', '-250,00' ou '(1.000,00)' em float."""
    if isinstance(raw, (int, float)):
        return float(raw)
    text = str(raw).strip().replace("R$", "").replace("\xa0", "").replace(" ", "")
    if not text or text.lower() in {"nan", "none", "-"}:
        return 0.0
    negative = text.startswith("-") or (text.startswith("(") and text.endswith(")"))
    text = text.strip("()-+")
    if "," in text:  # formato brasileiro: 1.234,56
        text = text.replace(".", "").replace(",", ".")
    value = float(text)
    return -value if negative else value


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Renomeia colunas conhecidas para data/descricao/valor."""
    mapping = {}
    for col in df.columns:
        norm = _normalize_name(col)
        for canonical, aliases in COLUMN_ALIASES.items():
            if norm in {_normalize_name(a) for a in aliases}:
                mapping[col] = canonical
    df = df.rename(columns=mapping)
    missing = {"data", "descricao", "valor"} - set(df.columns)
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {sorted(missing)}. "
                         f"Colunas encontradas: {list(df.columns)}")
    return df[["data", "descricao", "valor"]].copy()


def clean_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Padroniza tipos, remove linhas inválidas e deduplica transações."""
    df = normalize_columns(df)
    df["data"] = pd.to_datetime(df["data"], dayfirst=True, errors="coerce")
    df["descricao"] = (df["descricao"].astype(str).str.strip()
                       .str.replace(r"\s+", " ", regex=True))
    df["valor"] = df["valor"].apply(parse_valor)
    df = df.dropna(subset=["data"])
    df = df[(df["descricao"] != "") & (df["descricao"].str.lower() != "nan")]
    df = df[df["valor"] != 0]
    # Deduplicação: mesma data, descrição (sem caixa) e valor = lançamento repetido.
    df["_chave"] = (df["data"].dt.strftime("%Y-%m-%d") + "|"
                    + df["descricao"].str.lower() + "|" + df["valor"].round(2).astype(str))
    df = df.drop_duplicates(subset="_chave").drop(columns="_chave")
    df["tipo"] = df["valor"].apply(lambda v: "entrada" if v > 0 else "saida")
    return df.sort_values("data").reset_index(drop=True)
