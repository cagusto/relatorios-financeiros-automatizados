"""Relatório resumido em Markdown."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .kpis import category_summary, monthly_summary


def _brl(value: float) -> str:
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def build_markdown(df: pd.DataFrame, kpis: dict, out_path: str | Path) -> Path:
    monthly = monthly_summary(df)
    cats_out = category_summary(df, "saida")
    cats_in = category_summary(df, "entrada")

    lines = [
        "# Relatório Financeiro — Pequeno Negócio",
        "",
        f"**Período:** {kpis['periodo_inicio']} a {kpis['periodo_fim']} · "
        f"**Transações analisadas:** {kpis['total_transacoes']}",
        "",
        "## KPIs",
        "",
        "| Indicador | Valor |",
        "|---|---|",
        f"| Entradas | {_brl(kpis['entradas'])} |",
        f"| Saídas | {_brl(kpis['saidas'])} |",
        f"| Saldo | {_brl(kpis['saldo'])} |",
        f"| Margem sobre entradas | {kpis['margem']:.1%} |",
        f"| Ticket médio de entrada | {_brl(kpis['ticket_medio_entrada'])} |",
        "",
        "## Evolução mensal",
        "",
        "| Mês | Entradas | Saídas | Saldo | Saldo acumulado |",
        "|---|---|---|---|---|",
    ]
    for _, r in monthly.iterrows():
        lines.append(f"| {r['mes']} | {_brl(r['entradas'])} | {_brl(r['saidas'])} | "
                     f"{_brl(r['saldo'])} | {_brl(r['saldo_acumulado'])} |")
    lines += ["", "## Principais saídas por categoria", "",
              "| Categoria | Total | Participação |", "|---|---|---|"]
    for _, r in cats_out.iterrows():
        lines.append(f"| {r['categoria']} | {_brl(r['total'])} | {r['participacao']:.1%} |")
    lines += ["", "## Entradas por categoria", "",
              "| Categoria | Total | Participação |", "|---|---|---|"]
    for _, r in cats_in.iterrows():
        lines.append(f"| {r['categoria']} | {_brl(r['total'])} | {r['participacao']:.1%} |")
    lines += ["", "---", "*Gerado automaticamente por relatorios-financeiros-automatizados.*", ""]

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path
