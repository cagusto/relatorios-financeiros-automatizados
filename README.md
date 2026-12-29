# Relatórios Financeiros Automatizados para Pequenos Negócios

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![pandas](https://img.shields.io/badge/pandas-2.x-150458)
![openpyxl](https://img.shields.io/badge/openpyxl-3.x-green)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow)

Ferramenta de linha de comando em Python que transforma o extrato bruto de um
pequeno negócio (CSV ou Excel, no formato que o banco exporta) em um relatório
financeiro completo: planilha Excel com dashboard e gráficos, relatório resumido
em Markdown e CSV limpo e categorizado.

<p align="center">
🟢 <strong>Live Preview:</strong> <a href="https://cagusto.github.io/relatorios-financeiros-automatizados/powerbi/dashboard.html">Acesse o Dashboard Interativo</a>
</p>

## O que ela faz

1. **Ingestão flexível** — lê `.csv` (separador `;` ou `,`, UTF-8 ou latin-1) e
   `.xlsx`/`.xls`, reconhecendo nomes de coluna variados (`Data`, `Histórico`,
   `Valor`, `date`, `amount`...).
2. **Limpeza** — padroniza datas e valores no formato brasileiro
   (`R$ 1.234,56`, `-250,00`, `(1.000,00)`), remove linhas inválidas e
   **deduplica** lançamentos repetidos.
3. **Categorização por regras** — classifica cada transação (Vendas,
   Fornecedores, Aluguel, Utilidades, Impostos...) por palavras-chave
   configuráveis em JSON, sem precisar mexer no código.
4. **KPIs** — entradas, saídas, saldo, margem, ticket médio, evolução mensal
   com saldo acumulado e participação de cada categoria.
5. **Saídas prontas para o cliente**:
   - `relatorio_financeiro.xlsx` — aba **Dashboard** (KPIs, tabela mensal,
     gráficos de entradas × saídas e saídas por categoria) + aba
     **Lançamentos** limpos e categorizados, com filtros;
   - `relatorio_financeiro.md` — resumo executivo em Markdown;
   - `transacoes_limpos.csv` — base tratada para outras análises.

## Arquitetura

```
main.py                         # ponto de entrada
src/relatorios_financeiros/
├── ingest.py                   # leitura de CSV/Excel
├── cleaning.py                 # padronização, parse de valores, deduplicação
├── categorize.py               # regras de categorização
├── kpis.py                     # KPIs, resumo mensal e por categoria
├── excel_report.py             # planilha com dashboard e gráficos (openpyxl)
├── markdown_report.py          # relatório resumido em Markdown
├── sample_data.py              # gerador de dados fictícios de exemplo
└── cli.py                      # interface de linha de comando (argparse)
config/categorias.json          # regras de categorização editáveis
data/exemplo_transacoes.csv     # extrato fictício de 12 meses
exemplos/                       # saídas geradas a partir do exemplo
tests/                          # testes automatizados (pytest)
```

## Como executar

```bash
git clone https://github.com/cagusto/relatorios-financeiros-automatizados.git
cd relatorios-financeiros-automatizados
pip install -r requirements.txt

# 1) (opcional) gerar um extrato fictício de exemplo
python main.py gerar-exemplo

# 2) gerar os relatórios a partir de um extrato
python main.py gerar --entrada data/exemplo_transacoes.csv --saida outputs

# com regras de categorização próprias
python main.py gerar --entrada meu_extrato.xlsx --saida outputs --regras config/categorias.json
```

Saída no terminal (dados de exemplo):

```
Linhas lidas: 329 → após limpeza: 325
Entradas R$ 177,867.90 | Saídas R$ 98,683.41 | Saldo R$ 79,184.49 | Margem 44.5%
Excel:     outputs/relatorio_financeiro.xlsx
Relatório: outputs/relatorio_financeiro.md
CSV limpo: outputs/transacoes_limpos.csv
```

## Formato de entrada esperado

Três colunas — data, descrição e valor (positivo = entrada, negativo = saída):

```csv
data;descricao;valor
05/01/2025;PIX recebido - venda balcão;850,00
10/01/2025;Aluguel do ponto comercial;-1.800,00
```

## Testes

```bash
pip install pytest
pytest -q
```

Os testes cobrem o parse de valores brasileiros, deduplicação, categorização
por regras e a reconciliação dos KPIs (entradas − saídas = saldo).


## Dashboard estilo Power BI

Além do Excel, o projeto gera um **dashboard interativo** (HTML único, offline)
e traz um **kit Power BI** completo — tema, medidas DAX e consulta Power Query —
na pasta [`powerbi/`](powerbi/README.md):

```bash
python powerbi/gerar_dashboard_html.py   # gera powerbi/dashboard.html
```

Abra o `powerbi/dashboard.html` no navegador para ver KPIs, evolução mensal,
saídas por categoria e insights automáticos, com filtros de período e categoria.

## Screenshots

<!-- Adicione aqui capturas da aba Dashboard, por exemplo:
![Dashboard](docs/dashboard.png)
-->

## Roadmap

- [ ] Suporte a OFX (formato de extrato de vários bancos)
- [ ] Comparativo mês atual × mês anterior e alertas de variação
- [ ] Relatório em PDF
- [ ] Categorização assistida por aprendizado de máquina

## Licença

MIT — veja [LICENSE](LICENSE).

---

Desenvolvido por **Carlos Augusto** · [github.com/cagusto](https://github.com/cagusto)
