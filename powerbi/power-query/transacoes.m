// ============================================================
// Power Query (M) — carrega o CSV limpo gerado pelo pipeline
// Uso: Página Inicial > Transformar dados > Nova fonte > Consulta em branco
//      > Editor Avançado > colar este código > ajustar o caminho.
// O CSV usa separador ";" e colunas: data;descricao;valor;tipo;categoria
// ============================================================
let
    // >>> Ajuste o caminho para onde está o seu transacoes_limpos.csv <<<
    CaminhoArquivo = "C:\Users\SEU_USUARIO\relatorios-financeiros\exemplos\transacoes_limpos.csv",

    Fonte = Csv.Document(
        File.Contents(CaminhoArquivo),
        [Delimiter = ";", Columns = 5, Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),

    Tipos = Table.TransformColumnTypes(
        Cabecalhos,
        {
            {"data", type date},
            {"descricao", type text},
            {"valor", type number},
            {"tipo", type text},
            {"categoria", type text}
        },
        "en-US"   // valor no CSV usa ponto decimal (ex.: 1013.62)
    ),

    // Colunas auxiliares para os visuais
    ComAnoMes = Table.AddColumn(
        Tipos, "ano_mes",
        each Date.ToText([data], "yyyy-MM"), type text
    ),
    ComMesNome = Table.AddColumn(
        ComAnoMes, "mes_nome",
        each Text.Proper(Date.ToText([data], "MMM", "pt-BR")), type text
    ),
    ComValorAbs = Table.AddColumn(
        ComMesNome, "valor_abs",
        each Number.Abs([valor]), type number
    ),
    ComSinal = Table.AddColumn(
        ComValorAbs, "sinal",
        each if [valor] >= 0 then "Entrada" else "Saída", type text
    ),

    // Limpeza defensiva (o pipeline já entrega limpo, isto é cinto e suspensório)
    SemNulos = Table.SelectRows(
        ComSinal,
        each [data] <> null and [valor] <> null and [valor] <> 0
    ),
    Ordenado = Table.Sort(SemNulos, {{"data", Order.Ascending}})
in
    Ordenado
