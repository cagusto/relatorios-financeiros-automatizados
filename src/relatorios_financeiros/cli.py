"""Interface de linha de comando."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .categorize import categorize, load_rules
from .cleaning import clean_transactions
from .excel_report import build_workbook
from .ingest import read_transactions
from .kpis import compute_kpis
from .markdown_report import build_markdown
from .sample_data import write_sample_csv


def run_pipeline(input_path: str, output_dir: str, rules_path: str | None = None) -> dict:
    raw = read_transactions(input_path)
    clean = clean_transactions(raw)
    categorized = categorize(clean, load_rules(rules_path))
    kpis = compute_kpis(categorized)

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    excel = build_workbook(categorized, kpis, out / "relatorio_financeiro.xlsx")
    report = build_markdown(categorized, kpis, out / "relatorio_financeiro.md")
    csv_clean = out / "transacoes_limpos.csv"
    export = categorized.copy()
    export["data"] = export["data"].dt.strftime("%Y-%m-%d")
    export.to_csv(csv_clean, index=False, sep=";")

    return {"kpis": kpis, "excel": str(excel), "report": str(report), "csv": str(csv_clean),
            "linhas_entrada": len(raw), "linhas_limpos": len(categorized)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="relatorios-financeiros",
        description="Gera relatórios financeiros automatizados a partir de extratos CSV/Excel.")
    sub = parser.add_subparsers(dest="comando", required=True)

    gen = sub.add_parser("gerar-exemplo", help="Gera um CSV fictício de exemplo")
    gen.add_argument("--saida", default="data/exemplo_transacoes.csv")

    run = sub.add_parser("gerar", help="Processa um extrato e gera os relatórios")
    run.add_argument("--entrada", required=True, help="Arquivo .csv, .xlsx ou .xls do extrato")
    run.add_argument("--saida", default="outputs", help="Pasta de saída (padrão: outputs)")
    run.add_argument("--regras", default=None, help="JSON opcional de regras de categorização")

    args = parser.parse_args(argv)
    if args.comando == "gerar-exemplo":
        path = write_sample_csv(args.saida)
        print(f"Exemplo gerado em {path}")
        return 0

    result = run_pipeline(args.entrada, args.saida, args.regras)
    k = result["kpis"]
    print(f"Linhas lidas: {result['linhas_entrada']} → após limpeza: {result['linhas_limpos']}")
    print(f"Entradas R$ {k['entradas']:,.2f} | Saídas R$ {k['saidas']:,.2f} | "
          f"Saldo R$ {k['saldo']:,.2f} | Margem {k['margem']:.1%}")
    print(f"Excel:     {result['excel']}")
    print(f"Relatório: {result['report']}")
    print(f"CSV limpo: {result['csv']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
