"""Cálculo de KPIs financeiros a partir das transações categorizadas."""
from __future__ import annotations

import pandas as pd


def compute_kpis(df: pd.DataFrame) -> dict:
    entradas = float(df.loc[df["valor"] > 0, "valor"].sum())
    saidas = float(-df.loc[df["valor"] < 0, "valor"].sum())
    saldo = entradas - saidas
    margem = (saldo / entradas) if entradas else 0.0
    return {
        "total_transacoes": int(len(df)),
        "entradas": round(entradas, 2),
        "saidas": round(saidas, 2),
        "saldo": round(saldo, 2),
        "margem": round(margem, 4),
        "ticket_medio_entrada": round(entradas / max((df["valor"] > 0).sum(), 1), 2),
        "periodo_inicio": df["data"].min().date().isoformat() if len(df) else None,
        "periodo_fim": df["data"].max().date().isoformat() if len(df) else None,
    }


def monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Entradas, saídas e saldo por mês (YYYY-MM)."""
    work = df.copy()
    work["mes"] = work["data"].dt.to_period("M").astype(str)
    pivot = (work.assign(entradas=work["valor"].clip(lower=0),
                         saidas=-work["valor"].clip(upper=0))
             .groupby("mes")[["entradas", "saidas"]].sum().reset_index())
    pivot["saldo"] = pivot["entradas"] - pivot["saidas"]
    pivot["saldo_acumulado"] = pivot["saldo"].cumsum()
    return pivot.round(2)


def category_summary(df: pd.DataFrame, tipo: str = "saida") -> pd.DataFrame:
    """Totais por categoria para entradas ou saídas, do maior para o menor."""
    subset = df[df["tipo"] == tipo].copy()
    subset["valor_abs"] = subset["valor"].abs()
    summary = (subset.groupby("categoria")["valor_abs"].sum()
               .sort_values(ascending=False).reset_index()
               .rename(columns={"valor_abs": "total"}))
    total = summary["total"].sum()
    summary["participacao"] = (summary["total"] / total).round(4) if total else 0.0
    return summary.round(2)
