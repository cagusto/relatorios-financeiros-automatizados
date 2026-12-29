"""Geração da planilha Excel com dashboard profissional, tabelas e gráficos.

Visual alinhado ao dashboard HTML/Power BI do projeto: faixa de título
azul-marinho, cartões de KPI com faixa colorida, tabelas com linhas
alternadas, barras de dados e gráficos com a mesma paleta.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from .kpis import category_summary, monthly_summary

NAVY = "0F2A43"
NAVY2 = "16395C"
TEAL = "0E7C7B"
AMBER = "E8A13A"
GREEN = "1E9E6A"
RED = "C0504D"
INK = "1C2B3A"
MUTED = "6B7A8D"
CARD = "FFFFFF"
BAND = "F2F6FA"
LINE = "DCE4EE"
MONEY = 'R$ #,##0'
MONEY2 = 'R$ #,##0.00'
PCT = '0.0%'

thin = Side(style="thin", color=LINE)
card_border = Border(left=thin, right=thin, top=thin, bottom=thin)


def _fill(color: str) -> PatternFill:
    return PatternFill("solid", fgColor=color)


def _section_title(ws, row: int, text: str, subtitle: str = "") -> None:
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = Font(name="Calibri", size=13, bold=True, color=NAVY)
    if subtitle:
        sub = ws.cell(row=row + 1, column=1, value=subtitle)
        sub.font = Font(name="Calibri", size=10, italic=True, color=MUTED)


def _header_row(ws, row: int, values: list[str]) -> None:
    for col, value in enumerate(values, start=1):
        cell = ws.cell(row=row, column=col, value=value)
        cell.font = Font(name="Calibri", size=10.5, bold=True, color="FFFFFF")
        cell.fill = _fill(NAVY2)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = card_border
    ws.row_dimensions[row].height = 22


def _write_table(ws, start_row: int, df: pd.DataFrame, money_cols: set[str],
                 pct_cols: set[str] | None = None) -> int:
    """Escreve tabela com linhas alternadas; devolve a última linha escrita."""
    pct_cols = pct_cols or set()
    _header_row(ws, start_row, list(df.columns))
    for i, (_, row) in enumerate(df.iterrows()):
        r = start_row + 1 + i
        for c, col in enumerate(df.columns, start=1):
            cell = ws.cell(row=r, column=c, value=row[col])
            cell.font = Font(name="Calibri", size=10.5, color=INK)
            cell.fill = _fill(BAND if i % 2 else CARD)
            cell.border = card_border
            cell.alignment = Alignment(
                horizontal="left" if c == 1 else "right", vertical="center")
            if col in money_cols:
                cell.number_format = MONEY
            if col in pct_cols:
                cell.number_format = PCT
        ws.row_dimensions[r].height = 18
    return start_row + len(df)


def _kpi_card(ws, col: int, label: str, value, fmt: str, accent: str, sub: str) -> None:
    """Cartão de KPI em 2 colunas: faixa colorida, valor grande e legenda."""
    ws.merge_cells(start_row=4, start_column=col, end_row=4, end_column=col + 1)
    top = ws.cell(row=4, column=col, value=label.upper())
    top.font = Font(name="Calibri", size=9.5, bold=True, color="FFFFFF")
    top.alignment = Alignment(horizontal="center", vertical="center")
    ws.merge_cells(start_row=5, start_column=col, end_row=5, end_column=col + 1)
    val = ws.cell(row=5, column=col, value=value)
    val.number_format = fmt
    val.font = Font(name="Calibri", size=17, bold=True, color=NAVY)
    val.alignment = Alignment(horizontal="center", vertical="center")
    ws.merge_cells(start_row=6, start_column=col, end_row=6, end_column=col + 1)
    leg = ws.cell(row=6, column=col, value=sub)
    leg.font = Font(name="Calibri", size=9.5, color=MUTED)
    leg.alignment = Alignment(horizontal="center", vertical="center")
    for r in (4, 5, 6):
        for c in (col, col + 1):
            cell = ws.cell(row=r, column=c)
            cell.border = card_border
            cell.fill = _fill(accent if r == 4 else CARD)


def build_workbook(df: pd.DataFrame, kpis: dict, out_path: str | Path) -> Path:
    wb = Workbook()
    ws = wb.active
    ws.title = "Dashboard"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.print_options.horizontalCentered = True
    ws.sheet_view.showGridLines = False
    for col, width in zip("ABCDEFGH", [24, 19, 19, 19, 21, 19, 19, 19]):
        ws.column_dimensions[col].width = width

    # Faixa de título
    ws.merge_cells("A1:H1")
    title = ws["A1"]
    title.value = "Relatório Financeiro — Pequeno Negócio"
    title.font = Font(name="Calibri", size=19, bold=True, color="FFFFFF")
    title.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 38
    ws.merge_cells("A2:H2")
    sub = ws["A2"]
    sub.value = (f"Período: {kpis['periodo_inicio']} a {kpis['periodo_fim']}  ·  "
                 f"{kpis['total_transacoes']} transações  ·  "
                 f"sobraram R$ {kpis['saldo']:,.0f} no período "
                 f"(margem de {kpis['margem']:.1%})").replace(",", ".")
    sub.font = Font(name="Calibri", size=11, color="DCE7F3")
    sub.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[2].height = 24
    for r in (1, 2):
        for c in range(1, 9):
            ws.cell(row=r, column=c).fill = _fill(NAVY if r == 1 else NAVY2)

    # Cartões de KPI
    ws.row_dimensions[4].height = 20
    ws.row_dimensions[5].height = 30
    ws.row_dimensions[6].height = 18
    cards = [
        ("Entradas", kpis["entradas"], MONEY, TEAL, "tudo que entrou"),
        ("Saídas", kpis["saidas"], MONEY, AMBER,
         f"{kpis['saidas'] / kpis['entradas']:.0%} do que entrou" if kpis["entradas"] else ""),
        ("Saldo", kpis["saldo"], MONEY, GREEN if kpis["saldo"] >= 0 else RED,
         "sobrou no período" if kpis["saldo"] >= 0 else "faltou no período"),
        ("Margem", kpis["margem"], PCT, NAVY2,
         f"sobram R$ {kpis['margem'] * 100:,.0f} a cada R$ 100".replace(",", ".")),
    ]
    for i, (label, value, fmt, accent, leg) in enumerate(cards):
        _kpi_card(ws, 1 + i * 2, label, value, fmt, accent, leg)

    # Evolução mensal: tabela + gráfico combinado (barras + linha de saldo)
    monthly = monthly_summary(df)
    monthly_disp = monthly.rename(columns={
        "mes": "Mês", "entradas": "Entradas", "saidas": "Saídas",
        "saldo": "Saldo", "saldo_acumulado": "Saldo acumulado"})
    _section_title(ws, 8, "Evolução mensal",
                   "Entradas e saídas por mês; a linha mostra o saldo de cada mês.")
    end_row = _write_table(ws, 10, monthly_disp,
                           {"Entradas", "Saídas", "Saldo", "Saldo acumulado"})

    chart = BarChart()
    chart.type = "col"
    chart.title = "Entradas x Saídas por mês"
    chart.style = 2
    chart.y_axis.numFmt = MONEY
    chart.legend.position = "b"
    chart.add_data(Reference(ws, min_col=2, max_col=3, min_row=10, max_row=end_row),
                   titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=11, max_row=end_row))
    chart.series[0].graphicalProperties.solidFill = TEAL
    chart.series[1].graphicalProperties.solidFill = "D9A05B"
    chart.height, chart.width = 8.2, 17.5

    line = LineChart()
    line.add_data(Reference(ws, min_col=4, min_row=10, max_row=end_row),
                  titles_from_data=True)
    line.series[0].graphicalProperties.line.solidFill = NAVY
    line.series[0].graphicalProperties.line.width = 32000
    line.series[0].marker.symbol = "circle"
    line.series[0].marker.graphicalProperties.solidFill = "FFFFFF"
    line.series[0].marker.graphicalProperties.line.solidFill = NAVY
    line.series[0].smooth = True
    chart += line
    ws.add_chart(chart, f"A{end_row + 2}")

    # Saídas por categoria: tabela com barras de dados + gráfico de barras
    cats_out = category_summary(df, "saida")
    cats_disp = cats_out.rename(columns={
        "categoria": "Categoria", "total": "Total", "participacao": "Participação"})
    start = end_row + 21
    _section_title(ws, start, "Saídas por categoria",
                   "Do maior para o menor gasto — onde mora a oportunidade de economizar.")
    cat_end = _write_table(ws, start + 2, cats_disp, {"Total"}, {"Participação"})
    if len(cats_disp):
        ws.conditional_formatting.add(
            f"B{start + 3}:B{cat_end}",
            DataBarRule(start_type="num", start_value=0,
                        end_type="max", color=TEAL, showValue=True))

    cat_chart = BarChart()
    cat_chart.type = "bar"
    cat_chart.title = "Saídas por categoria"
    cat_chart.style = 2
    cat_chart.legend = None
    cat_chart.x_axis.numFmt = MONEY
    cat_chart.add_data(Reference(ws, min_col=2, min_row=start + 2, max_row=cat_end),
                       titles_from_data=True)
    cat_chart.set_categories(Reference(ws, min_col=1, min_row=start + 3, max_row=cat_end))
    cat_chart.series[0].graphicalProperties.solidFill = NAVY2
    cat_chart.height, cat_chart.width = 8.2, 15.5
    ws.add_chart(cat_chart, f"E{start}")

    # Aba de lançamentos limpos e categorizados
    ws2 = wb.create_sheet("Lançamentos")
    ws2.sheet_view.showGridLines = False
    export = df.copy()
    export["data"] = export["data"].dt.strftime("%d/%m/%Y")
    export = export[["data", "descricao", "categoria", "tipo", "valor"]].rename(columns={
        "data": "Data", "descricao": "Descrição", "categoria": "Categoria",
        "tipo": "Tipo", "valor": "Valor"})
    _write_table(ws2, 1, export, {"Valor"})
    for row in ws2.iter_rows(min_row=2, max_row=len(export) + 1, min_col=5, max_col=5):
        cell = row[0]
        cell.number_format = MONEY2
        cell.font = Font(name="Calibri", size=10.5, bold=True,
                         color=TEAL if cell.value > 0 else RED)
    ws2.auto_filter.ref = f"A1:E{len(export) + 1}"
    ws2.freeze_panes = "A2"
    for col, width in zip("ABCDE", [14, 52, 24, 12, 17]):
        ws2.column_dimensions[col].width = width

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)
    return out_path
