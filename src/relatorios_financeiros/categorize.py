"""Categorização de transações por regras configuráveis (palavras-chave)."""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

import pandas as pd

DEFAULT_RULES: dict[str, list[str]] = {
    "Vendas": ["venda", "pix recebido", "cartao credito", "cartão crédito", "boleto recebido"],
    "Fornecedores": ["fornecedor", "compra mercadoria", "estoque"],
    "Aluguel": ["aluguel", "locacao", "locação"],
    "Utilidades": ["energia", "agua", "água", "internet", "telefone", "gas", "gás"],
    "Impostos e taxas": ["imposto", "das", "taxa", "tarifa", "iof"],
    "Folha de pagamento": ["salario", "salário", "folha", "pro-labore", "pro labore"],
    "Marketing": ["marketing", "anuncio", "anúncio", "publicidade"],
    "Transporte": ["combustivel", "combustível", "motoboy", "frete", "uber"],
    "Software": ["software", "assinatura", "saas", "sistema"],
}


def _fold(text: str) -> str:
    return unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()


def load_rules(path: str | Path | None = None) -> dict[str, list[str]]:
    """Carrega regras de um JSON {categoria: [palavras-chave]} ou usa o padrão."""
    if path is None:
        return DEFAULT_RULES
    with open(path, encoding="utf-8") as fh:
        rules = json.load(fh)
    if not isinstance(rules, dict):
        raise ValueError("Arquivo de regras deve ser um objeto JSON {categoria: [palavras]}.")
    return {str(k): [str(w) for w in v] for k, v in rules.items()}


def categorize_one(descricao: str, valor: float, rules: dict[str, list[str]]) -> str:
    text = _fold(descricao)
    for categoria, keywords in rules.items():
        if any(_fold(kw) in text for kw in keywords):
            return categoria
    return "Outras receitas" if valor > 0 else "Outras despesas"


def categorize(df: pd.DataFrame, rules: dict[str, list[str]] | None = None) -> pd.DataFrame:
    rules = rules or DEFAULT_RULES
    df = df.copy()
    df["categoria"] = [categorize_one(d, v, rules) for d, v in zip(df["descricao"], df["valor"])]
    return df
