import pandas as pd
import pytest

from relatorios_financeiros.cleaning import clean_transactions, parse_valor


@pytest.mark.parametrize("raw,expected", [
    ("R$ 1.234,56", 1234.56),
    ("-250,00", -250.00),
    ("(1.000,00)", -1000.00),
    ("1234.56", 1234.56),
    (42, 42.0),
    ("", 0.0),
])
def test_parse_valor(raw, expected):
    assert parse_valor(raw) == pytest.approx(expected)


def test_clean_deduplicates_and_drops_invalid():
    df = pd.DataFrame({
        "Data": ["05/01/2025", "05/01/2025", "", "06/01/2025", "07/01/2025"],
        "Histórico": ["PIX recebido - venda", "PIX recebido - venda", "sem data",
                      "Aluguel", "Valor zero"],
        "Valor": ["R$ 500,00", "R$ 500,00", "100", "-1.800,00", "0"],
    })
    clean = clean_transactions(df)
    assert len(clean) == 2
    assert list(clean["tipo"]) == ["entrada", "saida"]
    assert clean["valor"].sum() == pytest.approx(-1300.0)


def test_clean_missing_column_raises():
    with pytest.raises(ValueError):
        clean_transactions(pd.DataFrame({"data": ["01/01/2025"], "valor": [10]}))
