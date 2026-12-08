# Resultados de referência

Gerado por `scripts/validar_local.py`: os mesmos SQLs de `sql/`, rodados num DuckDB local.
Os números do Athena devem bater com estes (medianas podem variar centavos: o Athena usa percentil aproximado).

## 01_total_clientes

|   total_linhas |   clientes_distintos |
|---------------:|---------------------:|
|          10000 |                10000 |


## 02_churn_total

|   total_clientes |   clientes_que_sairam |   pct_churn |
|-----------------:|----------------------:|------------:|
|            10000 |                  2037 |       20.37 |


## 03_churn_por_pais

| pais    |   clientes |   sairam |   pct_churn |
|:--------|-----------:|---------:|------------:|
| Germany |       2509 |      814 |       32.44 |
| Spain   |       2477 |      413 |       16.67 |
| France  |       5014 |      810 |       16.15 |


## 04_churn_por_genero

| genero   |   clientes |   sairam |   pct_churn |
|:---------|-----------:|---------:|------------:|
| Female   |       4543 |     1139 |       25.07 |
| Male     |       5457 |      898 |       16.46 |

|   pct_churn_feminino |   pct_churn_masculino |   diferenca_pp |   estatistica_z |   qui_quadrado | conclusao                |
|---------------------:|----------------------:|---------------:|----------------:|---------------:|:-------------------------|
|                25.07 |                 16.46 |           8.62 |           10.65 |         113.45 | Significativa (p < 0,05) |


## 05_churn_por_faixa_etaria

| faixa_etaria   |   clientes |   sairam |   pct_churn |
|:---------------|-----------:|---------:|------------:|
| 4. 50-59       |        869 |      487 |       56.04 |
| 5. 60-69       |        375 |      132 |       35.2  |
| 3. 40-49       |       2618 |      806 |       30.79 |
| 2. 30-39       |       4346 |      473 |       10.88 |
| 6. 70+         |        151 |       15 |        9.93 |
| 1. 18-29       |       1641 |      124 |        7.56 |


## 06_churn_por_saldo

| faixa_saldo        |   clientes |   sairam |   pct_churn |   saldo_medio |
|:-------------------|-----------:|---------:|------------:|--------------:|
| 1. Zero            |       3617 |      500 |       13.82 |           0   |
| 2. Ate 50 mil      |         75 |       26 |       34.67 |       39447.5 |
| 3. 50-100 mil      |       1509 |      300 |       19.88 |       83867.1 |
| 4. 100-150 mil     |       3830 |      987 |       25.77 |      123694   |
| 5. 150 mil ou mais |        969 |      224 |       23.12 |      166768   |

| status     |   clientes |   saldo_medio |   saldo_mediano |
|:-----------|-----------:|--------------:|----------------:|
| Permaneceu |       7963 |       72745.3 |         92072.7 |
| Saiu       |       2037 |       91108.5 |        109349   |


## 07_churn_por_produtos

|   qtd_produtos |   clientes |   sairam |   pct_churn |
|---------------:|-----------:|---------:|------------:|
|              1 |       5084 |     1409 |       27.71 |
|              2 |       4590 |      348 |        7.58 |
|              3 |        266 |      220 |       82.71 |
|              4 |         60 |       60 |      100    |


## 08_churn_por_atividade

| status_cliente   |   clientes |   sairam |   pct_churn |
|:-----------------|-----------:|---------:|------------:|
| Inativo          |       4849 |     1302 |       26.85 |
| Ativo            |       5151 |      735 |       14.27 |


## 09_churn_por_credit_score

| faixa_credit_score     |   clientes |   sairam |   pct_churn |   score_medio |
|:-----------------------|-----------:|---------:|------------:|--------------:|
| 1. Ruim (350-579)      |       2362 |      520 |       22.02 |         522   |
| 2. Regular (580-669)   |       3331 |      685 |       20.56 |         626.1 |
| 3. Bom (670-739)       |       2428 |      452 |       18.62 |         701.9 |
| 4. Muito bom (740-799) |       1224 |      252 |       20.59 |         766.2 |
| 5. Excelente (800-850) |        655 |      128 |       19.54 |         831.4 |


## 10_salario_saiu_vs_ficou

| status     |   clientes |   salario_medio |   salario_mediano |   desvio_padrao |
|:-----------|-----------:|----------------:|------------------:|----------------:|
| Permaneceu |       7963 |         99738.4 |             99645 |         57405.6 |
| Saiu       |       2037 |        101466   |            102461 |         57912.4 |


## 11_extra_pais_x_saldo

| pais    | tem_saldo   |   clientes |   pct_churn |
|:--------|:------------|-----------:|------------:|
| France  | Com saldo   |       2596 |       18.22 |
| France  | Saldo zero  |       2418 |       13.94 |
| Germany | Com saldo   |       2509 |       32.44 |
| Spain   | Com saldo   |       1278 |       19.56 |
| Spain   | Saldo zero  |       1199 |       13.59 |


## 13_extra_perfis_de_risco

| perfil                                 |   clientes |   sairam |   pct_churn |
|:---------------------------------------|-----------:|---------:|------------:|
| 1. Alemanha, 40-59 anos, inativo       |        560 |      341 |       60.89 |
| 2. Outros paises, 40-59 anos, inativo  |       1209 |      492 |       40.69 |
| 3. Demais clientes                     |       6702 |     1162 |       17.34 |
| 4. Menos de 40 anos, ativo, 2 produtos |       1529 |       42 |        2.75 |


## Testes estatísticos (scipy)

p < 0,05 = diferença significativa.

| variavel         | teste                     |   estatistica |   p_valor |
|:-----------------|:--------------------------|--------------:|----------:|
| gênero           | qui-quadrado              |        113.45 | 1.72e-26  |
| país             | qui-quadrado              |        301.26 | 3.83e-66  |
| cliente ativo    | qui-quadrado              |        243.76 | 5.95e-55  |
| nº de produtos   | qui-quadrado              |       1503.63 | 0         |
| saldo            | t de Welch (saiu x ficou) |         12.47 | 6.32e-35  |
| salário estimado | t de Welch (saiu x ficou) |          1.2  | 0.229     |
| credit score     | t de Welch (saiu x ficou) |         -2.63 | 0.00846   |
| idade            | t de Welch (saiu x ficou) |         30.42 | 4.71e-179 |


## Storage: CSV x Parquet

Partições: country=France, country=Germany, country=Spain

| formato                                 |   bytes |   arquivos |    kb |   pct_do_csv |
|:----------------------------------------|--------:|-----------:|------:|-------------:|
| CSV (texto)                             |  551599 |          1 | 538.7 |        100   |
| Parquet + Snappy, particionado por país |  197278 |          3 | 192.7 |         35.8 |
