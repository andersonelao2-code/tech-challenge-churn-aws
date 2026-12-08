"""Roda os SQLs de sql/ num DuckDB local, simulando o Athena, e salva os resultados.

Para que serve: gerar o gabarito (results/metrics/) para conferir os números que o
Athena devolver, e alimentar a apresentação. Os SQLs são os mesmos que vão para o
Athena; a única troca de dialeto é APPROX_PERCENTILE (Athena) -> quantile_cont (DuckDB),
por isso as medianas podem diferir do Athena na casa dos centavos.

Uso: python scripts/validar_local.py
Requer: data/raw/bank_customer_churn.csv (gerado por scripts/preparar_csv.py)
"""
import pathlib
import re

import duckdb
import pandas as pd
from scipy import stats

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CSV = RAIZ / "data" / "raw" / "bank_customer_churn.csv"
SAIDA = RAIZ / "results" / "metrics"
SAIDA.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()
con.execute("CREATE SCHEMA churn_db")
con.execute(f"CREATE TABLE churn_db.clientes AS SELECT * FROM read_csv_auto('{CSV.as_posix()}')")

md = [
    "# Resultados de referência",
    "",
    "Gerado por `scripts/validar_local.py`: os mesmos SQLs de `sql/`, rodados num DuckDB local.",
    "Os números do Athena devem bater com estes (medianas podem variar centavos: o Athena usa percentil aproximado).",
]

for arq in sorted((RAIZ / "sql").glob("[0-9][0-9]_*.sql")):
    if arq.name.startswith(("00", "12")):  # DDL específicos do Athena (CREATE EXTERNAL TABLE / CTAS)
        continue
    texto = re.sub(r"APPROX_PERCENTILE", "quantile_cont", arq.read_text(encoding="utf-8"))
    consultas = [q for q in texto.split(";") if re.search(r"\b(SELECT|WITH)\b", q)]
    md += ["", f"## {arq.stem}", ""]
    for i, q in enumerate(consultas):
        df = con.execute(q).df()
        sufixo = f"_{chr(97 + i)}" if len(consultas) > 1 else ""
        df.to_csv(SAIDA / f"{arq.stem}{sufixo}.csv", index=False)
        md += [df.to_markdown(index=False), ""]

# --- testes estatísticos de apoio (conferem o teste z feito em SQL na pergunta 4) ---
d = con.execute("SELECT * FROM churn_db.clientes").df()
testes = []
for col, nome in [("gender", "gênero"), ("country", "país"), ("active_member", "cliente ativo"),
                  ("products_number", "nº de produtos")]:
    chi2, p, *_ = stats.chi2_contingency(pd.crosstab(d[col], d.churn), correction=False)
    testes.append({"variavel": nome, "teste": "qui-quadrado", "estatistica": round(chi2, 2), "p_valor": f"{p:.2e}"})
for col, nome in [("balance", "saldo"), ("estimated_salary", "salário estimado"),
                  ("credit_score", "credit score"), ("age", "idade")]:
    r = stats.ttest_ind(d[d.churn == 1][col], d[d.churn == 0][col], equal_var=False)
    testes.append({"variavel": nome, "teste": "t de Welch (saiu x ficou)", "estatistica": round(r.statistic, 2),
                   "p_valor": f"{r.pvalue:.2e}"})
testes = pd.DataFrame(testes)
testes.to_csv(SAIDA / "testes_estatisticos.csv", index=False)
md += ["", "## Testes estatísticos (scipy)", "", "p < 0,05 = diferença significativa.", "",
       testes.to_markdown(index=False), ""]

# --- extra de storage: CSV x Parquet particionado (o que a query 12 faz no Athena) ---
pq = RAIZ / "data" / "processed" / "bank_churn_parquet"
con.execute(f"COPY churn_db.clientes TO '{pq.as_posix()}' "
            "(FORMAT PARQUET, COMPRESSION SNAPPY, PARTITION_BY (country), OVERWRITE_OR_IGNORE)")
tam_pq = sum(f.stat().st_size for f in pq.rglob("*.parquet"))
particoes = sorted(p.name for p in pq.iterdir() if p.is_dir())
storage = pd.DataFrame([
    {"formato": "CSV (texto)", "bytes": CSV.stat().st_size, "arquivos": 1},
    {"formato": "Parquet + Snappy, particionado por país", "bytes": tam_pq,
     "arquivos": len(list(pq.rglob("*.parquet")))},
])
storage["kb"] = (storage.bytes / 1024).round(1)
storage["pct_do_csv"] = (100 * storage.bytes / CSV.stat().st_size).round(1)
storage.to_csv(SAIDA / "storage_csv_vs_parquet.csv", index=False)
md += ["", "## Storage: CSV x Parquet", "", f"Partições: {', '.join(particoes)}", "",
       storage.to_markdown(index=False), ""]

(SAIDA / "respostas_referencia.md").write_text("\n".join(md), encoding="utf-8")
print(f"OK: {len(list(SAIDA.glob('*.csv')))} CSVs + respostas_referencia.md em {SAIDA}")
print(storage.to_string(index=False))
