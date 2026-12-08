# Tech Challenge — Fase 3 | POSTECH Data Analytics

**Análise de churn de clientes bancários na AWS: pipeline de dados em nuvem com Amazon S3 e
Amazon Athena, respondida com SQL.**

---

## 1. Identificação

| Campo | Valor |
|---|---|
| Turma | 2DTATBB |
| Grupo | Grupo 64 |
| Data de entrega | 10/12/2026 |

### Integrantes

| Nome completo | RM |
|---|---|
| Anderson Leão da Silva | RM377734 |
| Pricilla Teixeira da Silva | RM377773 |

---

## 2. Links da entrega

| Item | Link |
|---|---|
| Repositório | <https://github.com/andersonelao2-code/tech-challenge-churn-aws> |
| Vídeo (≤ 5 min) | _a definir_ |
| Apresentação | <https://github.com/andersonelao2-code/tech-challenge-churn-aws/blob/main/docs/apresentacao_executiva.pdf> |
| Evidências AWS | [`docs/evidencias/`](docs/evidencias/) (prints) · [`results/athena/resultados_athena.md`](results/athena/resultados_athena.md) (resultados das queries no Athena) |
| Scripts SQL | [`sql/`](sql/) |

---

## 3. O problema

Churn é a saída do cliente: ele encerra a conta e deixa de usar os produtos do banco. Cada saída é
perda direta (tarifas, produtos) e indireta (custo de aquisição para repor o cliente), e reter
costuma custar bem menos do que conquistar.

O desafio é montar uma **pipeline de análise de dados em nuvem** e usar **SQL** para entender
quais características estão ligadas à saída de clientes.

### Dataset

| Campo | Valor |
|---|---|
| Fonte | "Bank Customer Churn Prediction.csv", material da Fase 3 (mesma base pública do Kaggle "Bank Customer Churn Dataset") |
| Linhas × colunas | 10.000 × 12 (um cliente por linha, `customer_id` único) |
| Qualidade | 0 nulos, 0 duplicados. CSV original com quebra de linha CRLF, convertido para LF antes do upload (ver `data/README.md`) |
| Países | França (5.014), Alemanha (2.509), Espanha (2.477) |
| Alvo | `churn` (1 = saiu do banco): 2.037 clientes, 20,37% |

| Coluna | Tipo no Athena | Significado |
|---|---|---|
| `customer_id` | BIGINT | Identificador do cliente |
| `credit_score` | INT | Score de crédito (350–850) |
| `country` | STRING | País |
| `gender` | STRING | Gênero |
| `age` | INT | Idade (18–92) |
| `tenure` | INT | Anos como cliente (0–10) |
| `balance` | DOUBLE | Saldo em conta |
| `products_number` | INT | Produtos contratados (1–4) |
| `credit_card` | INT | Tem cartão de crédito (0/1) |
| `active_member` | INT | Cliente ativo (0/1) |
| `estimated_salary` | DOUBLE | Salário estimado |
| `churn` | INT | Saiu do banco (0/1) |

---

## 4. Arquitetura

```
CSV (CRLF→LF)  →  Amazon S3                 →  Glue Data Catalog        →  Amazon Athena  →  respostas
                  s3://tc-fase3-churn-         churn_db.clientes          SQL (Trino)
                  grupo64-2026/raw/
                  bank_churn/                  (tabela externa,
                                               schema-on-read)
                         └── curated/bank_churn_parquet/  ← CTAS em Parquet + Snappy, particionado por país (extra)
```

- **Onde está:** conta AWS do grupo, região **us-east-2 (Ohio)**, bucket `tc-fase3-churn-grupo64-2026`,
  executado em 08/12/2026.
- **S3** guarda o dado bruto (camada `raw`) e a versão otimizada (camada `curated`).
- **Athena** lê os arquivos direto do S3 no momento da consulta. A tabela é só metadado no
  catálogo. Não há servidor nem banco ligado o tempo todo. Cobrança: US$ 5 por TB escaneado.
- **Parquet particionado** (extra, matéria *Big Data Storage Structures*): formato colunar e
  comprimido, com uma pasta por país. Medido no Athena: a mesma query de churn por país leu
  **538,67 KB no CSV e 1,61 KB no Parquet (335 vezes menos dado escaneado)**.

Passo a passo no console: [`docs/guia_aws.md`](docs/guia_aws.md).

---

## 5. Respostas às perguntas analíticas

Números obtidos no **Amazon Athena** com os SQLs de [`sql/`](sql/)
([`results/athena/resultados_athena.md`](results/athena/resultados_athena.md)), idênticos ao gabarito local
([`results/metrics/respostas_referencia.md`](results/metrics/respostas_referencia.md)), exceto medianas
(o Athena usa percentil aproximado).

| # | Pergunta | Resposta | SQL |
|---|---|---|---|
| 1 | Quantos clientes há no dataset? | **10.000** clientes, todos com `customer_id` distinto | `01` |
| 2 | Qual a porcentagem de churn total? | **20,37%** (2.037 saíram) | `02` |
| 3 | Qual a taxa de churn por país? | **Alemanha 32,44%**, Espanha 16,67%, França 16,15%. A Alemanha tem 25% da base e 40% das saídas | `03` |
| 4 | Há diferença significativa entre gêneros? | **Sim.** Mulheres 25,07% x homens 16,46%. Teste z de duas proporções feito no Athena: z = 10,65 (qui² = 113,5, p < 0,001) | `04` |
| 5 | Faixas etárias com maior churn? | **50–59 anos: 56,0%**, 60–69: 35,2%, 40–49: 30,8%. 18–29 (7,6%) e 70+ (9,9%) são as mais fiéis | `05` |
| 6 | Maior saldo sai mais ou menos? | **Mais.** Saldo médio de quem saiu: 91,1 mil x 72,7 mil de quem ficou. Saldo zero (36% da base) tem só 13,8% de churn. Parte do efeito vem do país: a Alemanha não tem clientes com saldo zero | `06`, `11` |
| 7 | Relação entre nº de produtos e churn? | **Não linear.** 2 produtos: 7,6% (ponto ideal). 1 produto: 27,7%. 3 produtos: 82,7%. 4 produtos: 100% (60 de 60) | `07` |
| 8 | Clientes ativos saem menos? | **Sim.** Ativos 14,27% x inativos 26,85% (1,9x) | `08` |
| 9 | Relação entre crédito e churn? | **Praticamente nenhuma.** Churn entre 18,6% e 22,0% em todas as faixas. Score médio 645 (saiu) x 652 (ficou) | `09` |
| 10 | Salário médio: saiu x ficou | **Igual na prática.** 101,5 mil (saiu) x 99,7 mil (ficou), +1,7%. Teste t: p = 0,23, não significativo | `10` |

**Síntese** (`13`): combinando os fatores, o churn vai de **2,8%** (menos de 40 anos, ativo, 2
produtos) a **60,9%** (Alemanha, 40–59 anos, inativo).

**Recomendações:** régua de reativação de inativos · oferta do 2º produto para quem tem 1 e
revisão da carteira de quem tem 3 ou 4 · foco de retenção em 40–59 anos · plano específico para a
Alemanha.

### Limitações

- Análise descritiva (associação, não causa). Ex.: o efeito de saldo se mistura com o de país.
- Grupos pequenos pedem cautela: "até 50 mil" de saldo (75 clientes), 4 produtos (60).
- Não há data da saída nem histórico: não dá para saber o que aconteceu antes de cada churn.

---

## 6. Estrutura do repositório

```
.
├── README.md
├── CHECKLIST.md                       checklist de entrega (edital Fase 3)
├── requirements.txt
├── data/                              não versionado (ver data/README.md)
├── sql/                               00 DDL · 01–10 perguntas · 11–13 extras
├── scripts/
│   ├── preparar_csv.py                CRLF → LF (pré-requisito do Athena)
│   ├── validar_local.py               roda os SQLs em DuckDB → results/metrics/
│   ├── montar_apresentacao.py         gera docs/apresentacao_executiva.pptx
│   └── exportar_pdf.ps1               exporta o .pdf pelo PowerPoint
├── results/
│   ├── athena/resultados_athena.md    resultados reais das queries no Athena
│   └── metrics/                       gabarito local: um CSV por query + testes estatísticos
├── docs/
│   ├── apresentacao_executiva.pdf     apresentação de entrega
│   ├── evidencias/                    prints do console AWS (S3, Glue, Athena)
│   ├── guia_aws.md                    passo a passo no console
│   └── roteiro_video.md
└── submissao/                         entrega.json + gerador do PDF de submissão
```

---

## 7. Como reproduzir

**Na AWS:** siga [`docs/guia_aws.md`](docs/guia_aws.md) (bucket → upload → `sql/00` → `sql/01`–`13`).

**Localmente** (Python 3.12, sem AWS, para conferir os números):

```bash
pip install -r requirements.txt
python scripts/preparar_csv.py "caminho/Bank Customer Churn Prediction.csv"
python scripts/validar_local.py          # resultados em results/metrics/
python scripts/montar_apresentacao.py    # docs/apresentacao_executiva.pptx
powershell -File scripts/exportar_pdf.ps1  # .pdf (Windows + PowerPoint)
```

O `validar_local.py` roda os **mesmos arquivos SQL** num DuckDB. A única troca de dialeto é
`APPROX_PERCENTILE` → `quantile_cont`, por isso as medianas podem diferir do Athena em centavos.

---

## 8. Licença

MIT — ver [`LICENSE`](LICENSE). Dataset: uso acadêmico, conforme disponibilizado pela POSTECH/FIAP.
