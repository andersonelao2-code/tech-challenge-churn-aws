# results/

| Pasta | Conteúdo |
|---|---|
| `athena/` | `resultados_athena.md`: resultados reais das queries no Amazon Athena (08/12/2026) |
| `metrics/` | Um CSV por query (`01_…csv` a `13_…csv`; `_a`/`_b` quando o arquivo SQL tem duas consultas), `testes_estatisticos.csv`, `storage_csv_vs_parquet.csv` e o resumo `respostas_referencia.md` |
| `figures/` | Reservado; os gráficos estão nativos na apresentação (`docs/`) |

Tudo aqui é gerado por `python scripts/validar_local.py`, que roda os **mesmos SQLs** de `sql/`
num DuckDB local. Serve de gabarito: o Athena tem que devolver os mesmos números.
