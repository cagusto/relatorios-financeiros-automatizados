# Dashboard estilo Power BI — Relatório Financeiro

Duas formas de ver o mesmo relatório, com a mesma identidade visual
(azul-marinho `#0F2A43`, verde-azulado `#0E7C7B`, âmbar `#E8A13A`):

| Arquivo | O que é |
|---|---|
| `dashboard.html` | Dashboard interativo em arquivo único (abre no navegador, funciona offline, sem instalar nada). Filtros de período e categoria, KPIs, gráficos e insights automáticos. |
| `gerar_dashboard_html.py` | Regera o `dashboard.html` a partir de um CSV limpo novo. |
| `tema-relatorio-financeiro.json` | Tema para importar no Power BI Desktop (mesma paleta e tipografia). |
| `dax/medidas.dax` | Todas as medidas DAX (Entradas, Saídas, Saldo, Margem %, Ticket Médio, Melhor/Pior Mês etc.). |
| `power-query/transacoes.m` | Consulta Power Query (M) que carrega o `transacoes_limpos.csv`. |

> Quer só mostrar o resultado? Abra o **`dashboard.html`** — ele já vem com os
> dados de exemplo embutidos e é a referência visual do relatório no Power BI.

---

## Montando no Power BI Desktop (passo a passo)

### 1. Gerar os dados
Na raiz do projeto:

```bash
python main.py gerar --entrada data/exemplo_transacoes.csv --saida outputs
```

Isso cria `outputs/transacoes_limpos.csv` (ou use o de `exemplos/`).

### 2. Importar com o Power Query
1. Power BI Desktop → **Página Inicial → Transformar dados**.
2. **Nova fonte → Consulta em branco** → **Editor Avançado**.
3. Cole o conteúdo de `power-query/transacoes.m` e ajuste `CaminhoArquivo`.
4. Renomeie a consulta para **`Transacoes`** → **Fechar e aplicar**.

### 3. Tabela de datas (Calendario)
**Modelagem → Nova tabela** e cole a fórmula `Calendario` comentada no fim de
`dax/medidas.dax`. Depois:
- Relacione `Calendario[Date]` → `Transacoes[data]` (1 para muitos, direção única).
- **Modelagem → Marcar como tabela de datas** usando `Calendario[Date]`.
- Ordene a coluna `Mes` por `MesNumero` (Ferramentas de coluna → Classificar por coluna).

### 4. Medidas DAX
**Modelagem → Nova medida** para cada medida de `dax/medidas.dax`,
formatando conforme o comentário de cada uma (moeda, %, inteiro).
Dica: crie uma tabela vazia chamada `_Medidas` e guarde todas nela.

### 5. Aplicar o tema
**Exibição → Temas → Procurar temas** → selecione
`tema-relatorio-financeiro.json`. Isso já deixa cartões, gráficos, eixos e
segmentações com a paleta do projeto.

### 6. Montar as páginas

Canvas recomendado: **16:9**, fundo `#EEF1F5`, faixa de título azul-marinho
(caixa de texto ou retângulo) com o título em branco.

#### Página 1 — Visão Geral (a página do storytelling)
De cima para baixo, igual ao `dashboard.html`:

1. **Título + frase-resumo**: caixa de texto
   *"Como está a saúde financeira do negócio?"* e, abaixo, os valores de
   Entradas, Saídas, Saldo e Margem em cartões pequenos ou texto dinâmico.
2. **Linha de 6 cartões (KPI)**: Entradas · Saídas · Saldo · Margem % ·
   Ticket Médio · Melhor Mês (Saldo). Borda superior colorida em cada um
   (verde-azulado, âmbar, verde, azul-marinho…).
3. **Gráfico combinado** (colunas + linha) ocupando ~2/3 da largura:
   eixo X = `Calendario[AnoMes]`, colunas = `Entradas` e `Saídas`,
   linha = `Saldo`. Título: *"Evolução mensal — entradas, saídas e saldo"*.
4. **Gráfico de rosca** ao lado: legenda = `Transacoes[categoria]`,
   valores = `Saídas`. Título: *"Para onde vai o dinheiro?"*.
5. **Segmentações** no topo direito: `Calendario[Trimestre]` e
   `Transacoes[categoria]`.

#### Página 2 — Categorias
1. **Barras horizontais**: eixo Y = `categoria`, valores = `Saídas`,
   ordenado do maior para o menor, com `Participação da Categoria %`
   no tooltip. Título: *"Saídas por categoria"*.
2. Cartões: `Maior Categoria de Saída`, `Custos Fixos`, `% Custos Fixos`.
3. Tabela detalhada por categoria (Entradas, Saídas, Saldo) com
   formatação condicional em barras de dados na coluna Saídas.

#### Página 3 — Evolução
1. **Gráfico de área/linha**: `Saldo Acumulado` por `Calendario[AnoMes]`
   — mostra a reserva crescendo (ou encolhendo) ao longo do ano.
2. **Colunas mensais** de `Saldo` com cor condicional
   (verde ≥ 0, vermelho < 0) e `Variação Entradas %` em tooltip.
3. Cartões: `Melhor Mês (Saldo)`, `Pior Mês (Saldo)`,
   `Variação Entradas %`.

### 7. Publicar / compartilhar
- **Arquivo → Publicar** para o serviço do Power BI, ou
- exporte em PDF para enviar ao cliente, ou
- para uma demonstração rápida sem conta, use o `dashboard.html`.

---

## Regenerando o HTML com dados novos

```bash
python powerbi/gerar_dashboard_html.py --entrada outputs/transacoes_limpos.csv
```

O HTML é gerado com os dados embutidos, filtros de período/categoria,
gráficos em SVG e insights calculados automaticamente (tendência,
maior gasto, melhor/pior mês e saúde da margem).
