import pandas as pd
import pytest

from relatorios_financeiros.categorize import categorize, categorize_one, DEFAULT_RULES
from relatorios_financeiros.kpis import category_summary, compute_kpis, monthly_summary


def sample_df():
    return pd.DataFrame({
        "data": pd.to_datetime(["2025-01-05", "2025-01-10", "2025-02-05", "2025-02-20"]),
        "descricao": ["PIX recebido - venda", "Aluguel do ponto",
                      "Cartão crédito - vendas", "Energia elétrica"],
        "valor": [1000.0, -400.0, 2000.0, -100.0],
        "tipo": ["entrada", "saida", "entrada", "saida"],
    })


def test_categorize_rules_and_fallback():
    assert categorize_one("Pagamento de aluguel", -100, DEFAULT_RULES) == "Aluguel"
    assert categorize_one("Algo desconhecido", 50, DEFAULT_RULES) == "Outras receitas"
    assert categorize_one("Algo desconhecido", -50, DEFAULT_RULES) == "Outras despesas"


def test_kpis_reconcile():
    kpis = compute_kpis(categorize(sample_df()))
    assert kpis["entradas"] == 3000.0
    assert kpis["saidas"] == 500.0
    assert kpis["saldo"] == 2500.0
    assert kpis["margem"] == pytest.approx(2500 / 3000, abs=1e-4)


def test_monthly_and_category_summaries():
    df = categorize(sample_df())
    monthly = monthly_summary(df)
    assert list(monthly["mes"]) == ["2025-01", "2025-02"]
    assert monthly["saldo"].sum() == pytest.approx(2500.0)
    assert monthly["saldo_acumulado"].iloc[-1] == pytest.approx(2500.0)
    cats = category_summary(df, "saida")
    assert cats.iloc[0]["categoria"] == "Aluguel"
    assert cats["participacao"].sum() == pytest.approx(1.0)
