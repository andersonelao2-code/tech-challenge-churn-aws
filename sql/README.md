# sql/

Scripts do Amazon Athena (dialeto Trino). Rode no editor do Athena **um comando por vez**, na
ordem. O bucket usado é `tc-fase3-churn-grupo64-2026` (us-east-2). Em outra conta, troque o nome do bucket em `00` e `12`.

| Arquivo | O que faz |
|---|---|
| `00_criar_banco_e_tabela.sql` | `CREATE DATABASE churn_db`, `CREATE EXTERNAL TABLE churn_db.clientes` apontando para o S3 e query de validação da carga |
| `01_total_clientes.sql` | Pergunta 1: quantos clientes |
| `02_churn_total.sql` | Pergunta 2: % de churn total |
| `03_churn_por_pais.sql` | Pergunta 3: churn por país |
| `04_churn_por_genero.sql` | Pergunta 4: churn por gênero **e teste z de duas proporções calculado em SQL** |
| `05_churn_por_faixa_etaria.sql` | Pergunta 5: churn por faixa etária |
| `06_churn_por_saldo.sql` | Pergunta 6: churn por faixa de saldo e saldo médio/mediano de quem saiu x ficou |
| `07_churn_por_produtos.sql` | Pergunta 7: churn por número de produtos |
| `08_churn_por_atividade.sql` | Pergunta 8: churn de ativos x inativos |
| `09_churn_por_credit_score.sql` | Pergunta 9: churn por faixa de credit score (escala FICO) |
| `10_salario_saiu_vs_ficou.sql` | Pergunta 10: salário médio, mediano e desvio de quem saiu x ficou |
| `11_extra_pais_x_saldo.sql` | Extra: país x saldo zero (a Alemanha não tem clientes com saldo zero) |
| `12_extra_parquet_particionado.sql` | Extra (Storage): CTAS para Parquet + Snappy particionado por país |
| `13_extra_perfis_de_risco.sql` | Extra: churn dos perfis combinados de maior e menor risco |

Gabarito para conferir o Athena: `results/metrics/respostas_referencia.md`.
