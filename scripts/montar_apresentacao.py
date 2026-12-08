"""Gera docs/apresentacao_executiva.pptx a partir dos resultados em results/metrics/.

Mesma identidade visual da Fase 2 (verde-escuro, âmbar, Cambria + Calibri), gráficos
nativos do PowerPoint (editáveis). Os prints da AWS entram sozinhos quando existirem em
docs/evidencias/ com os nomes de EVIDENCIAS abaixo; enquanto não existirem, o slide mostra
um quadro "PENDENTE".

Uso:
    python scripts/validar_local.py        # gera results/metrics/
    python scripts/montar_apresentacao.py  # gera o .pptx
    (o PDF é exportado pelo PowerPoint: ver README, seção "Como reproduzir")
"""
from __future__ import annotations

import pathlib

import pandas as pd
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

RAIZ = pathlib.Path(__file__).resolve().parent.parent
M = RAIZ / "results" / "metrics"
EVID = RAIZ / "docs" / "evidencias"
DESTINO = RAIZ / "docs" / "apresentacao_executiva.pptx"

GRUPO = "Grupo 64"
TURMA = "2DTATBB"
INTEGRANTES = ["Anderson Leão da Silva", "Pricilla Teixeira da Silva"]
RODAPE = f"{GRUPO} · Tech Challenge Fase 3 · Churn bancário na AWS"

# paleta da Fase 2
VERDE_ESC = RGBColor(0x0B, 0x3D, 0x3A)
VERDE = RGBColor(0x0F, 0x5C, 0x57)
VERDE_MED = RGBColor(0x2E, 0x6B, 0x66)
VERDE_CLARO = RGBColor(0x9F, 0xD3, 0xCC)
VERDE_BG = RGBColor(0xEE, 0xF4, 0xF3)
VERDE_LINHA = RGBColor(0xD9, 0xE7, 0xE5)
AMBAR = RGBColor(0xE9, 0xB4, 0x4C)
VERMELHO = RGBColor(0xB0, 0x41, 0x2E)
VERMELHO_BG = RGBColor(0xFB, 0xED, 0xEA)
CINZA_BARRA = RGBColor(0xB9, 0xBF, 0xC9)
CINZA_TXT = RGBColor(0x5B, 0x62, 0x72)
TINTA = RGBColor(0x1C, 0x22, 0x30)
BRANCO = RGBColor(0xFF, 0xFF, 0xFF)
SERIF = "Cambria"
SANS = "Calibri"

# slides de evidência: (título, [(arquivo, recorte (x0, y0, x1, y1) no print 1568x667, legenda)])
EVIDENCIAS_SLIDES = [
    ("Amazon S3 e catálogo do Glue", [
        ("01_bucket_s3.png", (240, 40, 1560, 335),
         "Bucket tc-fase3-churn-grupo64-2026 (us-east-2): o CSV em raw/bank_churn/"),
        ("05_glue_data_catalog.png", (240, 0, 1568, 320),
         "AWS Glue Data Catalog: banco churn_db com as tabelas clientes (CSV) e clientes_parquet"),
    ]),
    ("Banco e tabela no Amazon Athena", [
        ("02_athena_banco_tabela.png", (0, 115, 1568, 640),
         "churn_db.clientes com as 12 colunas e a query de validação: 10.000 linhas, 0 nulos"),
    ]),
    ("Queries rodando no Amazon Athena", [
        ("03_athena_query.png", (0, 115, 1568, 595),
         "Pergunta 4: teste de significância calculado no próprio Athena (z = 10,65)"),
    ]),
]
EVIDENCIAS = [a for _, itens in EVIDENCIAS_SLIDES for a, _, _ in itens]

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
LAYOUT = prs.slide_layouts[6]  # em branco
W = prs.slide_width


def br(x: float, casas: int = 1) -> str:
    """Número no formato brasileiro: 1.234,5"""
    s = f"{x:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def ler(nome: str) -> pd.DataFrame:
    return pd.read_csv(M / f"{nome}.csv")


# ------------------------------------------------------------------ helpers --
def texto(slide, x, y, w, h, conteudo, tam=16, cor=TINTA, fonte=SANS, negrito=False,
          alinhar=PP_ALIGN.LEFT, ancora=MSO_ANCHOR.TOP, italico=False, espaco=1.1):
    """conteudo: str ou lista de str (parágrafos) ou lista de listas de (texto, dict_estilo)."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = ancora
    paragrafos = conteudo if isinstance(conteudo, list) else [conteudo]
    for i, par in enumerate(paragrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinhar
        p.line_spacing = espaco
        partes = par if isinstance(par, list) else [(par, {})]
        for trecho, est in partes:
            r = p.add_run()
            r.text = trecho
            f = r.font
            f.name = est.get("fonte", fonte)
            f.size = Pt(est.get("tam", tam))
            f.bold = est.get("negrito", negrito)
            f.italic = est.get("italico", italico)
            f.color.rgb = est.get("cor", cor)
    return tb


def retangulo(slide, x, y, w, h, cor, linha=None, forma=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(forma, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = cor
    if linha is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = linha
    s.shadow.inherit = False
    if forma == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.06
    return s


def cabecalho(slide, rotulo, titulo):
    texto(slide, Inches(0.6), Inches(0.42), Inches(12), Inches(0.3), rotulo.upper(), tam=11,
          cor=VERDE, negrito=True)
    texto(slide, Inches(0.6), Inches(0.72), Inches(12.1), Inches(0.9), titulo, tam=30,
          cor=VERDE_ESC, fonte=SERIF, negrito=True)


def rodape(slide, n, sql=None):
    texto(slide, Inches(0.6), Inches(7.05), Inches(8), Inches(0.25), RODAPE, tam=9, cor=CINZA_TXT)
    texto(slide, Inches(12.2), Inches(7.05), Inches(0.5), Inches(0.25), str(n), tam=9, cor=CINZA_TXT,
          alinhar=PP_ALIGN.RIGHT)
    if sql:
        texto(slide, Inches(6.2), Inches(7.05), Inches(5.8), Inches(0.25), f"Athena SQL: {sql}",
              tam=9, cor=VERDE, fonte="Consolas", alinhar=PP_ALIGN.RIGHT)


def cartao(slide, x, y, w, h, grande, legenda, estilo="claro"):
    fundo = {"claro": VERDE_BG, "escuro": VERDE_ESC, "alerta": VERMELHO_BG}[estilo]
    cor_num = {"claro": VERDE, "escuro": AMBAR, "alerta": VERMELHO}[estilo]
    cor_txt = BRANCO if estilo == "escuro" else TINTA
    retangulo(slide, x, y, w, h, fundo, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    pad = Inches(0.25)
    texto(slide, x + pad, y + Inches(0.18), w - 2 * pad, Inches(0.7), grande, tam=30, cor=cor_num,
          fonte=SERIF, negrito=True)
    texto(slide, x + pad, y + Inches(0.88), w - 2 * pad, h - Inches(1.0), legenda, tam=13.5,
          cor=cor_txt)


def grafico_barras(slide, x, y, w, h, categorias, valores, cores, horizontal=False,
                   formato='0.0"%"', tam_rotulo=13, eixo_max=None, legenda_serie="% churn"):
    dados = CategoryChartData()
    dados.categories = categorias
    dados.add_series(legenda_serie, valores)
    tipo = XL_CHART_TYPE.BAR_CLUSTERED if horizontal else XL_CHART_TYPE.COLUMN_CLUSTERED
    ch = slide.shapes.add_chart(tipo, x, y, w, h, dados).chart
    ch.has_legend = False
    ch.has_title = False
    ch.font.name = SANS
    ch.font.size = Pt(12)
    ch.font.color.rgb = TINTA
    plot = ch.plots[0]
    plot.gap_width = 55
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = formato
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size = Pt(tam_rotulo)
    dl.font.bold = True
    va = ch.value_axis
    va.visible = False
    va.has_major_gridlines = False
    va.minimum_scale = 0
    if eixo_max:
        va.maximum_scale = eixo_max
    ca = ch.category_axis
    ca.format.line.color.rgb = VERDE_LINHA
    ca.tick_labels.font.size = Pt(12)
    ca.has_major_gridlines = False
    if horizontal:
        ca.reverse_order = True
    serie = plot.series[0]
    for i, cor in enumerate(cores):
        pt = serie.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = cor
    return ch


def nota(slide, x, y, w, conteudo, tam=11.5):
    texto(slide, x, y, w, Inches(0.5), conteudo, tam=tam, cor=CINZA_TXT, italico=True)


def novo():
    return prs.slides.add_slide(LAYOUT)


def notas_orador(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt


# =================================================================== slides ==
n = 0

# 1 · Capa ---------------------------------------------------------------------
s = novo(); n += 1
retangulo(s, 0, 0, W, prs.slide_height, VERDE_ESC)
texto(s, Inches(0.7), Inches(1.0), Inches(7.5), Inches(0.3), "TECH CHALLENGE · FASE 3 · POSTECH FIAP",
      tam=12, cor=VERDE_CLARO, negrito=True)
texto(s, Inches(0.7), Inches(1.5), Inches(7.3), Inches(1.9), "Por que o cliente vai embora?", tam=48,
      cor=BRANCO, fonte=SERIF, negrito=True)
texto(s, Inches(0.7), Inches(3.45), Inches(6.8), Inches(0.9),
      "Pipeline de análise de churn bancário na nuvem, com Amazon S3 e Amazon Athena", tam=20, cor=VERDE_LINHA)
texto(s, Inches(0.7), Inches(5.25), Inches(6.8), Inches(1.2),
      [[(f"{GRUPO} · Turma {TURMA}", {"negrito": True, "cor": BRANCO, "tam": 15})],
       " · ".join(INTEGRANTES)], tam=14, cor=VERDE_LINHA, espaco=1.3)
# 100 pontos, 20 em âmbar = 20,37% de churn
lado, passo = Inches(0.3), Inches(0.43)
x0, y0 = Inches(8.55), Inches(1.15)
for i in range(100):
    lin, col = divmod(i, 10)
    cor = AMBAR if (lin * 10 + col) in {3, 8, 12, 17, 21, 26, 34, 39, 43, 48, 52, 57, 61, 66, 74, 79, 83, 88, 92, 97} else VERDE_MED
    retangulo(s, x0 + col * passo, y0 + lin * passo, lado, lado, cor, forma=MSO_SHAPE.OVAL)
texto(s, Inches(8.55), Inches(5.6), Inches(4.3), Inches(0.6),
      "1 em cada 5 clientes deixou o banco (20,4% de 10.000)", tam=13, cor=VERDE_CLARO, italico=True)
notas_orador(s, "Abertura: somos o Grupo 64. A pergunta de negócio é simples: por que o cliente vai embora? "
                "Montamos uma pipeline na AWS (S3 + Athena) e respondemos com SQL as 10 perguntas do desafio.")

# 2 · Problema e perguntas ----------------------------------------------------
s = novo(); n += 1
cabecalho(s, "01 · O problema", "Reter custa menos do que conquistar")
texto(s, Inches(0.6), Inches(1.75), Inches(5.3), Inches(4.8), [
    "Churn é a saída do cliente: ele encerra a conta e deixa de usar os produtos do banco.",
    "",
    "Cada saída é perda direta (tarifas, produtos) e indireta: repor esse cliente custa caro em aquisição.",
    "",
    [("Objetivo: ", {"negrito": True, "cor": VERDE}),
     ("montar uma pipeline de dados em nuvem e usar SQL para descobrir quais características "
      "estão ligadas à saída de clientes.", {})],
], tam=17, espaco=1.15)
perguntas = ["Quantos clientes há no dataset?", "Qual a % de churn total?", "Qual o churn por país?",
             "Há diferença significativa entre gêneros?", "Quais faixas etárias saem mais?",
             "Maior saldo sai mais ou menos?", "Qual a relação entre nº de produtos e churn?",
             "Clientes ativos saem menos?", "Há relação entre crédito e churn?",
             "Salário médio: quem saiu x quem ficou"]
retangulo(s, Inches(6.4), Inches(1.7), Inches(6.35), Inches(5.05), VERDE_BG, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
texto(s, Inches(6.7), Inches(1.88), Inches(5.8), Inches(0.35), "AS 10 PERGUNTAS ANALÍTICAS", tam=11,
      cor=VERDE, negrito=True)
for i, p in enumerate(perguntas):
    yy = Inches(2.3) + i * Inches(0.43)
    texto(s, Inches(6.7), yy, Inches(0.5), Inches(0.4), f"{i + 1:02d}", tam=15, cor=AMBAR, fonte=SERIF, negrito=True)
    texto(s, Inches(7.25), yy + Inches(0.02), Inches(5.3), Inches(0.4), p, tam=15)
rodape(s, n)

# 3 · Arquitetura ---------------------------------------------------------------
s = novo(); n += 1
cabecalho(s, "02 · A pipeline na AWS", "Do CSV às respostas, sem servidor para administrar")
etapas = [
    ("Dataset", "CSV com 10.000 clientes\n(quebra de linha corrigida\npara o padrão Unix)", CINZA_BARRA, TINTA),
    ("Amazon S3", "Data lake\npasta raw/bank_churn/\n(CSV de 539 KB)", VERDE_MED, BRANCO),
    ("Glue Catalog", "Banco churn_db\nTabela externa clientes\n(schema-on-read)", VERDE, BRANCO),
    ("Amazon Athena", "SQL (Trino) direto\nsobre os arquivos do S3\n13 queries", VERDE_ESC, BRANCO),
    ("Respostas", "Interpretação e\nrecomendações\n(esta apresentação)", AMBAR, TINTA),
]
bw, bh, gap = Inches(2.15), Inches(1.95), Inches(0.38)
xi, yi = Inches(0.6), Inches(2.0)
for i, (tit, desc, cor, cor_t) in enumerate(etapas):
    x = xi + i * (bw + gap)
    retangulo(s, x, yi, bw, bh, cor, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    texto(s, x + Inches(0.15), yi + Inches(0.2), bw - Inches(0.3), Inches(0.4), tit, tam=17, cor=cor_t,
          fonte=SERIF, negrito=True, alinhar=PP_ALIGN.CENTER)
    texto(s, x + Inches(0.15), yi + Inches(0.75), bw - Inches(0.3), Inches(1.1), desc.split("\n"), tam=12.5,
          cor=cor_t, alinhar=PP_ALIGN.CENTER, espaco=1.0)
    if i < len(etapas) - 1:
        seta = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + bw + Inches(0.05), yi + bh / 2 - Inches(0.14),
                                  gap - Inches(0.1), Inches(0.28))
        seta.fill.solid(); seta.fill.fore_color.rgb = CINZA_BARRA; seta.line.fill.background()
# ramo de storage
x_s3 = xi + (bw + gap)
retangulo(s, x_s3, Inches(4.45), bw * 3 + gap * 2, Inches(0.85), VERDE_BG, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
texto(s, x_s3 + Inches(0.2), Inches(4.55), bw * 3 + gap * 2 - Inches(0.4), Inches(0.7), [
    [("Camada curated (extra): ", {"negrito": True, "cor": VERDE}),
     ("CTAS no Athena grava a tabela em Parquet + Snappy, particionada por país, em ", {}),
     ("curated/bank_churn_parquet/", {"fonte": "Consolas", "tam": 12})]], tam=13)
texto(s, Inches(0.6), Inches(5.6), Inches(12.1), Inches(1.3), [
    [("Por que essa arquitetura: ", {"negrito": True, "cor": VERDE}),
     ("o dado fica no S3 (barato e durável) e a tabela é só metadado. O Athena lê os arquivos na hora da "
      "consulta e cobra por volume escaneado (US$ 5 por TB). Não há banco ligado 24 horas nem servidor para manter. "
      "O mesmo desenho serve para 10 mil ou 10 bilhões de linhas.", {})]], tam=14.5, espaco=1.15)
rodape(s, n, "sql/00_criar_banco_e_tabela.sql")

# 4 · Evidências AWS ------------------------------------------------------------
import tempfile
from PIL import Image

TMP = pathlib.Path(tempfile.mkdtemp(prefix="evid_"))
num_evid = 0
for titulo_ev, itens in EVIDENCIAS_SLIDES:
    s = novo(); n += 1
    cabecalho(s, "03 · Evidências na AWS", titulo_ev)
    area_y, area_h = Inches(1.65), Inches(5.3)
    slot_h = area_h // len(itens)
    for k, (arq, recorte, legenda) in enumerate(itens):
        num_evid += 1
        y = area_y + k * slot_h
        texto(s, Inches(0.6), y, Inches(12.1), Inches(0.35), f"{num_evid}. {legenda}", tam=13, cor=CINZA_TXT,
              negrito=True)
        caixa_w, caixa_h = Inches(12.1), slot_h - Inches(0.5)
        caminho = EVID / arq
        if caminho.exists():
            with Image.open(caminho) as im:
                x0, y0, x1, y1 = recorte
                rec = im.convert("RGB").crop((x0, y0, min(x1, im.width), min(y1, im.height)))
            tmp = TMP / arq
            rec.save(tmp)
            escala = min(caixa_w / rec.width, caixa_h / rec.height)
            pw, ph = int(rec.width * escala), int(rec.height * escala)
            pic = s.shapes.add_picture(str(tmp), Inches(0.6) + (caixa_w - pw) // 2, y + Inches(0.4), pw, ph)
            pic.line.color.rgb = CINZA_BARRA
        else:
            r = retangulo(s, Inches(0.6), y + Inches(0.4), caixa_w, caixa_h, VERMELHO_BG, linha=VERMELHO)
            r.line.dash_style = MSO_LINE_DASH_STYLE.DASH
            texto(s, Inches(0.6), y + Inches(0.4) + caixa_h / 2 - Inches(0.3), caixa_w, Inches(0.6),
                  f"PENDENTE: docs/evidencias/{arq}", tam=14, cor=VERMELHO, negrito=True, alinhar=PP_ALIGN.CENTER)
    rodape(s, n, "sql/04_churn_por_genero.sql" if titulo_ev.startswith("Queries") else "sql/00_criar_banco_e_tabela.sql")

# Código SQL (o edital pede o código das queries no vídeo) ----------------------
def codigo(slide, x, y, w, h, titulo, sql, tam=11):
    retangulo(slide, x, y, w, h, VERDE_ESC, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    texto(slide, x + Inches(0.25), y + Inches(0.15), w - Inches(0.5), Inches(0.3), titulo, tam=11,
          cor=AMBAR, negrito=True)
    linhas = sql.strip("\n").split("\n")
    texto(slide, x + Inches(0.25), y + Inches(0.5), w - Inches(0.5), h - Inches(0.6), linhas, tam=tam,
          cor=BRANCO, fonte="Consolas", espaco=1.0)


SQL_DDL_BANCO = """
CREATE DATABASE IF NOT EXISTS churn_db;

CREATE EXTERNAL TABLE IF NOT EXISTS churn_db.clientes (
    customer_id      BIGINT,
    credit_score     INT,
    country          STRING,
    gender           STRING,
    age              INT,
    tenure           INT,
    balance          DOUBLE,
    products_number  INT,
    credit_card      INT,
    active_member    INT,
    estimated_salary DOUBLE,
    churn            INT
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
LINES TERMINATED BY '\\n'
STORED AS TEXTFILE
LOCATION 's3://tc-fase3-churn-grupo64-2026/raw/bank_churn/'
TBLPROPERTIES ('skip.header.line.count' = '1');
"""
SQL_VALIDA = """
SELECT COUNT(*)                AS linhas,
       COUNT(*) - COUNT(churn) AS churn_nulo
FROM churn_db.clientes;

-- resultado: 10000 linhas | 0 nulos
"""
s = novo(); n += 1
cabecalho(s, "03 · Código SQL no Athena", "Criação do banco e da tabela externa")
codigo(s, Inches(0.6), Inches(1.65), Inches(7.6), Inches(5.25), "sql/00_criar_banco_e_tabela.sql", SQL_DDL_BANCO, tam=11)
codigo(s, Inches(8.45), Inches(1.65), Inches(4.25), Inches(2.3), "Validação da carga", SQL_VALIDA, tam=11)
texto(s, Inches(8.45), Inches(4.2), Inches(4.25), Inches(2.6), [
    [("Tabela externa: ", {"negrito": True, "cor": VERDE_ESC}),
     ("o Athena não copia os dados. A tabela só descreve as colunas e aponta para o arquivo no S3 (LOCATION).", {})],
    [("Schema-on-read: ", {"negrito": True, "cor": VERDE_ESC}),
     ("o formato é aplicado na hora da leitura; a linha de cabeçalho do CSV é ignorada.", {})],
], tam=13, espaco=1.15)
rodape(s, n, "sql/00_criar_banco_e_tabela.sql")

SQL_Q = [
    ("sql/02 · churn total", """
SELECT COUNT(*)  AS total_clientes,
       SUM(churn) AS sairam,
       ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)
                  AS pct_churn
FROM churn_db.clientes;"""),
    ("sql/03 · churn por país", """
SELECT country AS pais, COUNT(*) AS clientes,
       ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)
               AS pct_churn
FROM churn_db.clientes
GROUP BY country
ORDER BY pct_churn DESC;"""),
    ("sql/07 · churn por nº de produtos", """
SELECT products_number AS qtd_produtos,
       COUNT(*) AS clientes,
       ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)
               AS pct_churn
FROM churn_db.clientes
GROUP BY products_number
ORDER BY products_number;"""),
    ("sql/08 · ativos x inativos", """
SELECT CASE WHEN active_member = 1
            THEN 'Ativo' ELSE 'Inativo' END AS status,
       COUNT(*) AS clientes,
       ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)
               AS pct_churn
FROM churn_db.clientes
GROUP BY 1 ORDER BY pct_churn DESC;"""),
]
s = novo(); n += 1
cabecalho(s, "03 · Código SQL no Athena", "Queries das perguntas: um arquivo .sql por pergunta")
for k, (tit, q) in enumerate(SQL_Q):
    cx = Inches(0.6) + (k % 2) * Inches(6.15)
    cy = Inches(1.6) + (k // 2) * Inches(2.62)
    codigo(s, cx, cy, Inches(5.95), Inches(2.47), tit, q, tam=11)
rodape(s, n, "sql/01 a sql/13 no repositório")

# 5 · A base --------------------------------------------------------------------
s = novo(); n += 1
cabecalho(s, "04 · Os dados", "10.000 clientes, 12 colunas, base limpa")
dic = [("customer_id", "BIGINT", "Identificador do cliente"), ("credit_score", "INT", "Score de crédito (350–850)"),
       ("country", "STRING", "País: França, Alemanha, Espanha"), ("gender", "STRING", "Gênero"),
       ("age", "INT", "Idade (18–92)"), ("tenure", "INT", "Anos como cliente (0–10)"),
       ("balance", "DOUBLE", "Saldo em conta"), ("products_number", "INT", "Produtos contratados (1–4)"),
       ("credit_card", "INT", "Tem cartão de crédito (0/1)"), ("active_member", "INT", "Cliente ativo (0/1)"),
       ("estimated_salary", "DOUBLE", "Salário estimado"), ("churn", "INT", "Saiu do banco (0/1): alvo")]
tab = s.shapes.add_table(len(dic) + 1, 3, Inches(0.6), Inches(1.7), Inches(7.4), Inches(4.9)).table
tab.columns[0].width, tab.columns[1].width, tab.columns[2].width = Inches(2.3), Inches(1.2), Inches(3.9)
for j, cab in enumerate(["Coluna", "Tipo", "Significado"]):
    c = tab.cell(0, j); c.text = cab
for i, linha in enumerate(dic, start=1):
    for j, v in enumerate(linha):
        tab.cell(i, j).text = v
for i in range(len(dic) + 1):
    tab.rows[i].height = Inches(0.37)
    for j in range(3):
        c = tab.cell(i, j)
        c.fill.solid()
        c.fill.fore_color.rgb = VERDE if i == 0 else (VERDE_BG if i % 2 == 0 else BRANCO)
        c.margin_top = c.margin_bottom = Inches(0.03)
        for p in c.text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(12)
                r.font.name = "Consolas" if (j == 0 and i > 0) else SANS
                r.font.bold = i == 0
                r.font.color.rgb = BRANCO if i == 0 else TINTA
cartao(s, Inches(8.4), Inches(1.7), Inches(4.35), Inches(1.55), "Base limpa",
       "0 nulos, 0 linhas duplicadas e 10.000 customer_id distintos: cada linha é um cliente")
cartao(s, Inches(8.4), Inches(3.4), Inches(4.35), Inches(3.2), "Armadilha evitada",
       "O CSV original vem com quebra de linha do Windows (CRLF). No Athena, o \\r grudava na última coluna "
       "e todo churn virava NULL. Corrigimos antes do upload (scripts/preparar_csv.py) e a query de "
       "validação confere: 0 nulos.", estilo="alerta")
rodape(s, n, "sql/00_criar_banco_e_tabela.sql")

# 6 · P1 e P2 -------------------------------------------------------------------
p2 = ler("02_churn_total").iloc[0]
p1 = ler("01_total_clientes").iloc[0]
s = novo(); n += 1
cabecalho(s, "Perguntas 1 e 2 · Tamanho da base e churn total", "1 em cada 5 clientes saiu do banco")
cartao(s, Inches(0.6), Inches(1.8), Inches(5.9), Inches(2.1), br(p1.clientes_distintos, 0).replace(",0", ""),
       f"clientes no dataset ({br(p1.total_linhas, 0)} linhas, todas com customer_id distinto)")
cartao(s, Inches(6.85), Inches(1.8), Inches(5.9), Inches(2.1), f"{br(p2.pct_churn, 2)}%",
       f"de churn: {br(p2.clientes_que_sairam, 0)} clientes encerraram a conta", estilo="escuro")
# barra 100%
ficou = 100 - p2.pct_churn
bx, by, bw_, bh_ = Inches(0.6), Inches(4.4), Inches(12.15), Inches(0.75)
retangulo(s, bx, by, int(bw_ * ficou / 100), bh_, VERDE_MED)
retangulo(s, bx + int(bw_ * ficou / 100), by, int(bw_ * p2.pct_churn / 100), bh_, AMBAR)
texto(s, bx + Inches(0.2), by, Inches(6), bh_, f"Permaneceram: {br(ficou, 2)}%", tam=15, cor=BRANCO, negrito=True,
      ancora=MSO_ANCHOR.MIDDLE)
texto(s, bx + int(bw_ * ficou / 100) + Inches(0.1), by, Inches(2.4), bh_, f"Saíram: {br(p2.pct_churn, 2)}%",
      tam=15, cor=TINTA, negrito=True, ancora=MSO_ANCHOR.MIDDLE)
texto(s, Inches(0.6), Inches(5.5), Inches(12.1), Inches(1.2), [
    [("Leitura: ", {"negrito": True, "cor": VERDE}),
     ("é uma taxa alta para um banco. Os 20,4% viram a régua das próximas perguntas: "
      "grupo acima dessa média sai mais do que o normal, grupo abaixo é mais fiel.", {})]], tam=15)
rodape(s, n, "sql/01_total_clientes.sql · sql/02_churn_total.sql")

# 7 · P3 país -------------------------------------------------------------------
d3 = ler("03_churn_por_pais")
nomes_pais = {"Germany": "Alemanha", "Spain": "Espanha", "France": "França"}
s = novo(); n += 1
cabecalho(s, "Pergunta 3 · Churn por país", "Na Alemanha, o churn é o dobro de França e Espanha")
grafico_barras(s, Inches(0.5), Inches(1.7), Inches(7.3), Inches(4.4), [nomes_pais[p] for p in d3.pais],
               list(d3.pct_churn), [VERMELHO if p == "Germany" else CINZA_BARRA for p in d3.pais],
               horizontal=True, tam_rotulo=15)
al = d3[d3.pais == "Germany"].iloc[0]
cartao(s, Inches(8.2), Inches(1.75), Inches(4.55), Inches(1.75), f"{br(al.pct_churn)}%",
       f"de churn na Alemanha contra 16% nos outros dois países", estilo="alerta")
cartao(s, Inches(8.2), Inches(3.65), Inches(4.55), Inches(1.75), "25% → 40%",
       "a Alemanha tem 1 em cada 4 clientes, mas responde por 4 em cada 10 saídas")
nota(s, Inches(0.6), Inches(6.25), Inches(12), "Achado ligado: nenhum cliente alemão tem saldo zero, e saldo zero é o "
     "grupo mais fiel (pergunta 6). Isso explica parte da diferença, mas não toda.")
rodape(s, n, "sql/03_churn_por_pais.sql")

# 8 · P4 gênero ----------------------------------------------------------------
d4 = ler("04_churn_por_genero_a")
t4 = ler("04_churn_por_genero_b").iloc[0]
s = novo(); n += 1
cabecalho(s, "Pergunta 4 · Churn por gênero", "Sim: mulheres saem 1,5 vez mais que homens, e não é acaso")
grafico_barras(s, Inches(0.5), Inches(1.7), Inches(6.6), Inches(4.4),
               ["Feminino" if g == "Female" else "Masculino" for g in d4.genero], list(d4.pct_churn),
               [VERMELHO if g == "Female" else CINZA_BARRA for g in d4.genero], eixo_max=32, tam_rotulo=16)
cartao(s, Inches(7.5), Inches(1.75), Inches(5.25), Inches(1.9), f"z = {br(t4.estatistica_z, 2)}",
       f"teste de duas proporções feito no próprio Athena (qui² = {br(t4.qui_quadrado, 1)}). "
       "Acima de 1,96 já é significativo a 5%. Aqui, p < 0,001.", estilo="escuro")
cartao(s, Inches(7.5), Inches(3.8), Inches(5.25), Inches(1.75), "45% → 56%",
       "as mulheres são 45% da base, mas 56% das saídas")
nota(s, Inches(0.6), Inches(6.25), Inches(12), f"Diferença de {br(t4.diferenca_pp, 1)} pontos percentuais. "
     "Significância estatística diz que a diferença é real. O motivo (produto, atendimento, oferta) pede investigação.")
rodape(s, n, "sql/04_churn_por_genero.sql")

# 9 · P5 idade -----------------------------------------------------------------
d5 = ler("05_churn_por_faixa_etaria").sort_values("faixa_etaria")
rot5 = [f.split(". ")[1].replace("-", "–") for f in d5.faixa_etaria]
cores5 = [VERMELHO if r == "50–59" else (AMBAR if r in ("40–49", "60–69") else CINZA_BARRA) for r in rot5]
s = novo(); n += 1
cabecalho(s, "Pergunta 5 · Churn por faixa etária", "Mais da metade dos clientes de 50 a 59 anos saiu")
grafico_barras(s, Inches(0.5), Inches(1.7), Inches(7.6), Inches(4.4), [f"{r} anos" for r in rot5],
               list(d5.pct_churn), cores5, eixo_max=65, tam_rotulo=14)
cartao(s, Inches(8.45), Inches(1.75), Inches(4.3), Inches(1.75), "56%",
       "de churn entre 50 e 59 anos: quase 3x a média", estilo="alerta")
cartao(s, Inches(8.45), Inches(3.65), Inches(4.3), Inches(1.75), "35% → 63%",
       "quem tem de 40 a 59 anos é 35% da base e 63% das saídas")
nota(s, Inches(0.6), Inches(6.25), Inches(12), "Jovens (18–29) e 70+ são os mais fiéis (menos de 10%). "
     "O risco se concentra na faixa de maior renda e patrimônio, a mais disputada pela concorrência.")
rodape(s, n, "sql/05_churn_por_faixa_etaria.sql")

# 10 · P6 saldo ----------------------------------------------------------------
d6 = ler("06_churn_por_saldo_a")
d6b = ler("06_churn_por_saldo_b").set_index("status")
rot6 = [f.split(". ")[1].replace("Ate", "Até") for f in d6.faixa_saldo]
s = novo(); n += 1
cabecalho(s, "Pergunta 6 · Saldo e churn", "Quem tem saldo sai mais. Saldo zero é o grupo mais fiel")
grafico_barras(s, Inches(0.5), Inches(1.7), Inches(7.6), Inches(4.4), rot6, list(d6.pct_churn),
               [VERDE if r == "Zero" else (AMBAR if r == "Até 50 mil" else VERMELHO if r == "100-150 mil" else CINZA_BARRA)
                for r in rot6], eixo_max=40, tam_rotulo=14)
cartao(s, Inches(8.45), Inches(1.75), Inches(4.3), Inches(1.75),
       f"{br(d6b.loc['Saiu', 'saldo_medio'] / 1000, 0)} mil",
       f"saldo médio de quem saiu contra {br(d6b.loc['Permaneceu', 'saldo_medio'] / 1000, 0)} mil de quem ficou "
       "(+25%)", estilo="escuro")
cartao(s, Inches(8.45), Inches(3.65), Inches(4.3), Inches(1.75), "13,8%",
       "de churn entre os 36% de clientes com saldo zero, bem abaixo da média de 20,4%")
nota(s, Inches(0.6), Inches(6.25), Inches(12), "Cuidado: a faixa \"Até 50 mil\" tem só 75 clientes. E o efeito se mistura "
     "com o país (a Alemanha não tem saldo zero). Mesmo dentro de França e Espanha, quem tem saldo sai mais (18–20% x 14%).")
rodape(s, n, "sql/06_churn_por_saldo.sql · sql/11_extra_pais_x_saldo.sql")

# 11 · P7 produtos ------------------------------------------------------------
d7 = ler("07_churn_por_produtos")
cores7 = {1: AMBAR, 2: VERDE, 3: VERMELHO, 4: VERMELHO}
s = novo(); n += 1
cabecalho(s, "Pergunta 7 · Número de produtos", "Dois produtos é o ponto ideal. Três ou mais é sinal de saída")
grafico_barras(s, Inches(0.5), Inches(1.7), Inches(7.6), Inches(4.4),
               [f"{q} produto{'s' if q > 1 else ''}\n({br(c, 0)} clientes)" for q, c in zip(d7.qtd_produtos, d7.clientes)],
               list(d7.pct_churn), [cores7[q] for q in d7.qtd_produtos], eixo_max=112, tam_rotulo=15)
cartao(s, Inches(8.45), Inches(1.75), Inches(4.3), Inches(1.75), "7,6% x 27,7%",
       "churn com 2 produtos contra 1 produto: o segundo produto prende o cliente")
cartao(s, Inches(8.45), Inches(3.65), Inches(4.3), Inches(1.75), "280 de 326",
       "clientes com 3 ou 4 produtos saíram (86%). Os 60 com 4 produtos saíram todos", estilo="alerta")
nota(s, Inches(0.6), Inches(6.25), Inches(12), "A relação não é linear. 3 e 4 produtos são só 3% da base: hipóteses a "
     "investigar são venda empurrada, tarifa acumulada ou consolidação antes de migrar de banco.")
rodape(s, n, "sql/07_churn_por_produtos.sql")

# 12 · P8 ativos ---------------------------------------------------------------
d8 = ler("08_churn_por_atividade")
s = novo(); n += 1
cabecalho(s, "Pergunta 8 · Clientes ativos x inativos", "Sim: clientes inativos saem quase 2 vezes mais")
grafico_barras(s, Inches(0.5), Inches(1.7), Inches(6.6), Inches(4.4), list(d8.status_cliente), list(d8.pct_churn),
               [VERMELHO if st == "Inativo" else VERDE for st in d8.status_cliente], eixo_max=32, tam_rotulo=16)
cartao(s, Inches(7.5), Inches(1.75), Inches(5.25), Inches(1.75), "26,9% x 14,3%",
       "churn de inativos contra ativos (1,9x)", estilo="alerta")
cartao(s, Inches(7.5), Inches(3.65), Inches(5.25), Inches(1.75), "48% → 64%",
       "os inativos são metade da base e quase 2 de cada 3 saídas")
nota(s, Inches(0.6), Inches(6.25), Inches(12), "Inatividade é o sinal mais acionável: aparece antes da saída e pode ser "
     "monitorada todo mês para disparar uma ação de retenção.")
rodape(s, n, "sql/08_churn_por_atividade.sql")

# 13 · P9 crédito --------------------------------------------------------------
d9 = ler("09_churn_por_credit_score")
rot9 = [f.split(". ")[1].split(" (")[0] + "\n" + f.split("(")[1].rstrip(")") for f in d9.faixa_credit_score]
s = novo(); n += 1
cabecalho(s, "Pergunta 9 · Credit score e churn", "Praticamente não: o churn fica perto de 20% em todas as faixas")
grafico_barras(s, Inches(0.5), Inches(1.7), Inches(7.6), Inches(4.4), rot9, list(d9.pct_churn),
               [CINZA_BARRA] * len(d9), eixo_max=30, tam_rotulo=14)
cartao(s, Inches(8.45), Inches(1.75), Inches(4.3), Inches(1.75), "18,6% a 22,0%",
       "variação entre as faixas. Só o score \"ruim\" fica um pouco acima da média", estilo="claro")
cartao(s, Inches(8.45), Inches(3.65), Inches(4.3), Inches(1.75), "645 x 652",
       "score médio de quem saiu e de quem ficou: 7 pontos numa escala de 500")
nota(s, Inches(0.6), Inches(6.25), Inches(12), "O teste t acusa diferença (p = 0,008) por causa do tamanho da amostra, "
     "mas o efeito é pequeno demais para orientar ação. Score de crédito não explica churn nesta base.")
rodape(s, n, "sql/09_churn_por_credit_score.sql")

# 14 · P10 salário --------------------------------------------------------------
d10 = ler("10_salario_saiu_vs_ficou").set_index("status")
s = novo(); n += 1
cabecalho(s, "Pergunta 10 · Salário estimado", "O salário não diferencia quem sai de quem fica")
grafico_barras(s, Inches(0.5), Inches(1.7), Inches(6.6), Inches(4.4), ["Permaneceu", "Saiu"],
               [d10.loc["Permaneceu", "salario_medio"] / 1000, d10.loc["Saiu", "salario_medio"] / 1000],
               [CINZA_BARRA, CINZA_BARRA], formato='0.0" mil"', eixo_max=125, tam_rotulo=16,
               legenda_serie="Salário médio (mil)")
dif = 100 * (d10.loc["Saiu", "salario_medio"] / d10.loc["Permaneceu", "salario_medio"] - 1)
cartao(s, Inches(7.5), Inches(1.75), Inches(5.25), Inches(1.75), f"+{br(dif)}%",
       "salário médio de quem saiu em relação a quem ficou: diferença mínima")
cartao(s, Inches(7.5), Inches(3.65), Inches(5.25), Inches(1.75), "p = 0,23",
       "o teste t não encontra diferença significativa: a distribuição de salários é a mesma nos dois grupos")
nota(s, Inches(0.6), Inches(6.25), Inches(12), "Medianas no Athena: 102,3 mil (saiu) e 99,2 mil (ficou), na moeda do dataset. Salário não serve "
     "para identificar risco de churn. Os sinais estão em comportamento (atividade, produtos) e perfil (idade, país).")
rodape(s, n, "sql/10_salario_saiu_vs_ficou.sql")

# 15 · Storage -----------------------------------------------------------------
st = ler("storage_csv_vs_parquet")
s = novo(); n += 1
cabecalho(s, "Extra · Big Data Storage Structures", "Em Parquet, o Athena leu 335 vezes menos dado")
# medição real no Athena ("Dados verificados"), mesma pergunta 3 nas duas tabelas
grafico_barras(s, Inches(0.5), Inches(1.7), Inches(6.6), Inches(4.2),
               ["Tabela CSV\n(churn_db.clientes)", "Tabela Parquet\n(churn_db.clientes_parquet)"],
               [538.67, 1.61], [CINZA_BARRA, VERDE], formato='0.00" KB"', eixo_max=640, tam_rotulo=16,
               legenda_serie="Dados verificados no Athena (KB)")
cartao(s, Inches(7.5), Inches(1.75), Inches(5.25), Inches(1.75), "538,67 → 1,61 KB",
       "dados verificados pelo Athena na mesma query de churn por país (é o que o Athena cobra)", estilo="escuro")
texto(s, Inches(7.5), Inches(3.75), Inches(5.25), Inches(2.4), [
    [("Colunar: ", {"negrito": True, "cor": VERDE}), ("lê só as 2 colunas da query, não as 12.", {})],
    [("Comprimido (Snappy): ", {"negrito": True, "cor": VERDE}),
     (f"a tabela inteira ocupa {br(st.pct_do_csv.iloc[1], 0)}% do CSV.", {})],
    [("Particionado por país: ", {"negrito": True, "cor": VERDE}), ("filtro por país lê 1 das 3 pastas.", {})],
], tam=14.5, espaco=1.2)
nota(s, Inches(0.6), Inches(6.25), Inches(12), "Medido no console do Athena (evidência em docs/evidencias/04). "
     "Em 10 mil linhas a economia é de centavos. Em bilhões de linhas, é o que torna a análise viável.")
rodape(s, n, "sql/12_extra_parquet_particionado.sql")

# 16 · Síntese / perfis -------------------------------------------------------
d13 = ler("13_extra_perfis_de_risco")
rot13 = [p.split(". ")[1].replace("paises", "países") for p in d13.perfil]
s = novo(); n += 1
cabecalho(s, "Síntese · Combinando os fatores", "O risco vai de 3% a 61% conforme o perfil")
grafico_barras(s, Inches(0.5), Inches(1.7), Inches(8.0), Inches(4.4),
               [f"{r}\n({br(c, 0)} clientes)" for r, c in zip(rot13, d13.clientes)], list(d13.pct_churn),
               [VERMELHO, AMBAR, CINZA_BARRA, VERDE], horizontal=True, eixo_max=75, tam_rotulo=15)
texto(s, Inches(8.85), Inches(1.75), Inches(3.9), Inches(4.4), [
    [("Pesam no churn", {"negrito": True, "cor": VERMELHO, "tam": 16})],
    "Idade (40–59) · Inatividade · País (Alemanha) · Nº de produtos (1, ou 3 e 4) · Gênero · Ter saldo",
    "",
    [("Não pesam", {"negrito": True, "cor": VERDE, "tam": 16})],
    "Salário estimado · Credit score",
], tam=14, espaco=1.15)
nota(s, Inches(0.6), Inches(6.25), Inches(12), "Os 560 clientes alemães inativos de 40–59 anos saem em 61% dos casos. "
     "Os 1.529 clientes ativos com menos de 40 anos e 2 produtos, em 2,8%.")
rodape(s, n, "sql/13_extra_perfis_de_risco.sql")

# 17 · Recomendações -----------------------------------------------------------
s = novo(); n += 1
retangulo(s, 0, 0, W, prs.slide_height, VERDE_ESC)
texto(s, Inches(0.6), Inches(0.42), Inches(12), Inches(0.3), "CONCLUSÕES E PRÓXIMOS PASSOS", tam=11,
      cor=VERDE_CLARO, negrito=True)
texto(s, Inches(0.6), Inches(0.72), Inches(12.1), Inches(0.9), "Onde o banco deve agir primeiro", tam=30,
      cor=BRANCO, fonte=SERIF, negrito=True)
acoes = [
    ("Reativar inativos", "Régua mensal: cliente que ficou inativo entra numa ação de retenção antes de sair."),
    ("Segundo produto", "Oferecer o 2º produto a quem tem 1 (27,7% → 7,6%). Revisar a carteira de quem tem 3 ou 4."),
    ("Foco em 40–59 anos", "Atendimento e ofertas para a faixa que mais sai e tem mais patrimônio."),
    ("Plano para a Alemanha", "Entender o que a concorrência local oferece. País responde por 40% das saídas."),
]
cw, ch_ = Inches(5.95), Inches(1.55)
for i, (t, dsc) in enumerate(acoes):
    lin, col = divmod(i, 2)
    x = Inches(0.6) + col * (cw + Inches(0.25)); y = Inches(1.85) + lin * (ch_ + Inches(0.22))
    retangulo(s, x, y, cw, ch_, RGBColor(0x17, 0x56, 0x51), forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    texto(s, x + Inches(0.25), y + Inches(0.18), Inches(0.6), Inches(0.6), f"{i + 1}", tam=30, cor=AMBAR,
          fonte=SERIF, negrito=True)
    texto(s, x + Inches(0.85), y + Inches(0.22), cw - Inches(1.05), Inches(0.4), t, tam=18, cor=BRANCO, negrito=True)
    texto(s, x + Inches(0.85), y + Inches(0.66), cw - Inches(1.05), Inches(0.85), dsc, tam=14, cor=VERDE_LINHA)
texto(s, Inches(0.6), Inches(5.6), Inches(12.1), Inches(1.2), [
    [("Próximos passos da pipeline: ", {"negrito": True, "cor": AMBAR}),
     ("Glue Crawler para catalogar novas cargas automaticamente · dashboard no QuickSight sobre as mesmas "
      "tabelas · modelo preditivo de churn (como na Fase 2) para pontuar cada cliente todo mês.", {})]],
     tam=15, cor=VERDE_LINHA, espaco=1.15)
texto(s, Inches(0.6), Inches(7.05), Inches(8), Inches(0.25), RODAPE, tam=9, cor=VERDE_CLARO)
texto(s, Inches(12.2), Inches(7.05), Inches(0.5), Inches(0.25), str(n), tam=9, cor=VERDE_CLARO, alinhar=PP_ALIGN.RIGHT)

# ------------------------------------------------------------- anotações --
# Texto para ler na apresentação (aparece em "Anotações" no PowerPoint).
# Formato: quem fala; nas perguntas, PERGUNTA e depois RESPOSTA. ~4 min 30 s lidos.
NOTAS = [
    # 1 capa
    "[ANDERSON]\nOlá, somos o Grupo 64, turma 2DTATBB: eu, Anderson, e a Pricilla. "
    "Montamos uma pipeline na AWS, com S3 e Athena, para entender por que o cliente sai do banco.",
    # 2 problema
    "[ANDERSON]\nChurn é quando o cliente encerra a conta, e reter sai mais barato do que conquistar outro. "
    "Estas são as dez perguntas do desafio.",
    # 3 pipeline
    "[ANDERSON]\nO CSV foi para um bucket no S3, a tabela fica no catálogo do Glue "
    "e o Athena roda o SQL direto sobre o arquivo.",
    # 4 evidências S3 + Glue
    "[ANDERSON]\nEste é o bucket no S3, com o dataset na pasta raw. "
    "Embaixo, as tabelas registradas no catálogo do Glue.",
    # 5 evidências Athena banco
    "[ANDERSON]\nAqui o banco churn_db no Athena, com a tabela clientes e as 12 colunas. "
    "A validação deu 10 mil linhas e nenhum nulo.",
    # 6 evidências query
    "[ANDERSON]\nE aqui a consulta da pergunta 4 executada no Athena.",
    # 7 código: criação
    "[ANDERSON]\nO código de criação: o banco churn_db e uma tabela externa, "
    "que não copia os dados, só descreve as colunas e aponta para o arquivo no S3.",
    # 8 código: consultas
    "[ANDERSON]\nE estas são algumas queries das perguntas. Cada pergunta tem seu arquivo SQL, "
    "e a taxa de churn é a média da coluna churn em cada grupo.",
    # 9 os dados
    "[ANDERSON]\nA base tem 12 colunas, sem nulos e sem duplicados. Corrigimos a quebra de linha do arquivo "
    "antes do upload, senão o Athena leria a coluna churn vazia. Agora, a Pricilla apresenta as respostas.",
    # 10 P1 e P2
    "[PRICILLA]\nPERGUNTA 1: Quantos clientes estão presentes no dataset?\n"
    "PERGUNTA 2: Qual a porcentagem de churn total?\n"
    "RESPOSTA: São 10 mil clientes, e 2.037 saíram: 20,37% de churn, um em cada cinco. "
    "Essa é a nossa régua.",
    # 11 P3 país
    "[PRICILLA]\nPERGUNTA 3: Qual a taxa de churn por país?\n"
    "RESPOSTA: A Alemanha tem 32% de churn, o dobro de França e Espanha, que ficam em 16%. "
    "Tem um quarto dos clientes e 40% das saídas.",
    # 12 P4 gênero
    "[PRICILLA]\nPERGUNTA 4: Existe diferença significativa de churn entre gêneros?\n"
    "RESPOSTA: Sim. Mulheres saem 25%, homens 16,5%. O teste no Athena deu z igual a 10,65, "
    "bem acima de 1,96: a diferença não é acaso.",
    # 13 P5 idade
    "[PRICILLA]\nPERGUNTA 5: Quais são as faixas etárias com maior índice de churn?\n"
    "RESPOSTA: De 50 a 59 anos, com 56%: mais da metade saiu. Depois vêm 60 a 69 e 40 a 49 anos. "
    "Jovens quase não saem.",
    # 14 P6 saldo
    "[PRICILLA]\nPERGUNTA 6: Clientes com maior saldo tendem a sair mais ou menos do banco?\n"
    "RESPOSTA: Saem mais. O saldo médio de quem saiu é 91 mil, contra 73 mil de quem ficou, "
    "e quem tem saldo zero é o grupo mais fiel.",
    # 15 P7 produtos
    "[PRICILLA]\nPERGUNTA 7: Qual é a relação entre o número de produtos e o churn?\n"
    "RESPOSTA: Não é linear. Com dois produtos o churn cai para 7,6%. Com um produto é 27,7%, "
    "e com três ou quatro quase todos saem.",
    # 16 P8 ativos
    "[PRICILLA]\nPERGUNTA 8: Clientes ativos têm menor probabilidade de churn?\n"
    "RESPOSTA: Sim. Inativos saem quase o dobro: 26,9% contra 14,3% dos ativos.",
    # 17 P9 crédito
    "[PRICILLA]\nPERGUNTA 9: Existe alguma relação entre crédito e churn?\n"
    "RESPOSTA: Praticamente não. O churn fica entre 18 e 22% em todas as faixas de credit score.",
    # 18 P10 salário
    "[PRICILLA]\nPERGUNTA 10: Compare o salário estimado médio entre clientes que saíram e os que permaneceram.\n"
    "RESPOSTA: É quase igual, cerca de 100 mil nos dois grupos, e o teste confirma que a diferença "
    "não é significativa.",
    # 19 storage
    "[ANDERSON]\nComo extra, guardamos uma cópia da tabela em Parquet, um formato que grava os dados "
    "por coluna e comprimidos. Rodamos a mesma pergunta nas duas tabelas e o resultado foi idêntico: "
    "as respostas não mudam. O ganho está no processamento: o Athena leu 538 KB no CSV "
    "e só 1,6 KB no Parquet, 335 vezes menos. Com grandes volumes, isso reduz custo e tempo de consulta.",
    # 20 síntese
    "[ANDERSON]\nJuntando os fatores: cliente alemão, de 40 a 59 anos e inativo tem 61% de churn. "
    "Ativo, com menos de 40 anos e dois produtos, só 2,8%.",
    # 21 recomendações
    "[ANDERSON]\nRecomendamos reativar inativos, oferecer o segundo produto, focar em 40 a 59 anos "
    "e um plano para a Alemanha. Obrigado!",
]
assert len(NOTAS) == len(prs.slides), (len(NOTAS), len(prs.slides))
for sl, txt in zip(prs.slides, NOTAS):
    sl.notes_slide.notes_text_frame.text = txt

DESTINO.parent.mkdir(parents=True, exist_ok=True)
prs.save(DESTINO)
pend = [a for a in EVIDENCIAS if not (EVID / a).exists()]  # lista de arquivos
print(f"OK: {DESTINO} ({n} slides)")
if pend:
    print("PENDENTE (prints da AWS): " + ", ".join(pend))
