"""Gerador de dados fictícios de exemplo (pequeno negócio, 12 meses)."""
from __future__ import annotations

import random
from pathlib import Path

import pandas as pd

DESCRICOES_ENTRADA = [
    "PIX recebido - venda balcão", "Cartão crédito - vendas do dia",
    "Boleto recebido - cliente mensalista", "PIX recebido - encomenda",
]
DESCRICOES_SAIDA = [
    ("Compra mercadoria - fornecedor Alfa", 800, 3500),
    ("Aluguel do ponto comercial", 1800, 1800),
    ("Energia elétrica", 280, 520),
    ("Internet fibra empresarial", 149, 149),
    ("DAS - imposto Simples Nacional", 420, 980),
    ("Salário funcionário", 2200, 2200),
    ("Marketing - anúncio redes sociais", 150, 600),
    ("Combustível entregas", 200, 700),
    ("Assinatura sistema de gestão", 99, 99),
    ("Tarifa bancária", 25, 60),
]


def generate_sample(months: int = 12, seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed)
    rows = []
    for month in range(1, months + 1):
        growth = 1 + (month - 1) * 0.03  # negócio crescendo ~3% ao mês
        for _ in range(rng.randint(14, 22)):
            rows.append({
                "data": f"{rng.randint(1, 28):02d}/{month:02d}/2025",
                "descricao": rng.choice(DESCRICOES_ENTRADA),
                "valor": round(rng.uniform(120, 1400) * growth, 2),
            })
        for descricao, low, high in DESCRICOES_SAIDA:
            rows.append({
                "data": f"{rng.randint(1, 28):02d}/{month:02d}/2025",
                "descricao": descricao,
                "valor": -round(rng.uniform(low, high), 2),
            })
    df = pd.DataFrame(rows)
    # Inclui duplicados e linhas sujas de propósito, para demonstrar a limpeza.
    df = pd.concat([df, df.head(3)], ignore_index=True)
    df.loc[len(df)] = ["", "Linha inválida sem data", 100]
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)


def write_sample_csv(path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    generate_sample().to_csv(path, index=False, sep=";")
    return path
