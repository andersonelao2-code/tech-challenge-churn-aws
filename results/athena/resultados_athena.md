# Resultados obtidos no Amazon Athena

Execução real em **08/12/2026**, conta AWS do grupo, região **us-east-2 (Ohio)**, workgroup
`primary`, Athena engine v3. Bucket: `s3://tc-fase3-churn-grupo64-2026/`. Resultados das
consultas gravados em `s3://tc-fase3-churn-grupo64-2026/athena-results/`.

**Conferência com o gabarito local** (`results/metrics/`): todas as contagens, taxas, médias e o
teste z são **idênticos**. Só as medianas diferem, porque o Athena usa `APPROX_PERCENTILE`
(percentil aproximado):

| Mediana | Athena | Gabarito local (exata) |
|---|---|---|
| Saldo, permaneceu | 90.616,64 | 92.072,7 |
| Saldo, saiu | 109.500,00 | 109.349,3 |
| Salário, permaneceu | 99.248,90 | 99.645,0 |
| Salário, saiu | 102.283,90 | 102.461,0 |

## 00 · Validação da carga (`Dados verificados: 538,67 KB`)

| linhas | churn_nulo | credit_score_nulo | salario_nulo |
|---|---|---|---|
| 10000 | 0 | 0 | 0 |

## 01 · Total de clientes
| total_linhas | clientes_distintos |
|---|---|
| 10000 | 10000 |

## 02 · Churn total
| total_clientes | clientes_que_sairam | pct_churn |
|---|---|---|
| 10000 | 2037 | 20.37 |

## 03 · Churn por país
| pais | clientes | sairam | pct_churn |
|---|---|---|---|
| Germany | 2509 | 814 | 32.44 |
| Spain | 2477 | 413 | 16.67 |
| France | 5014 | 810 | 16.15 |

## 04 · Churn por gênero
| genero | clientes | sairam | pct_churn |
|---|---|---|---|
| Female | 4543 | 1139 | 25.07 |
| Male | 5457 | 898 | 16.46 |

| pct_churn_feminino | pct_churn_masculino | diferenca_pp | estatistica_z | qui_quadrado | conclusao |
|---|---|---|---|---|---|
| 25.07 | 16.46 | 8.62 | 10.65 | 113.45 | Significativa (p < 0,05) |

## 05 · Churn por faixa etária
| faixa_etaria | clientes | sairam | pct_churn |
|---|---|---|---|
| 4. 50-59 | 869 | 487 | 56.04 |
| 5. 60-69 | 375 | 132 | 35.2 |
| 3. 40-49 | 2618 | 806 | 30.79 |
| 2. 30-39 | 4346 | 473 | 10.88 |
| 6. 70+ | 151 | 15 | 9.93 |
| 1. 18-29 | 1641 | 124 | 7.56 |

## 06 · Saldo
| faixa_saldo | clientes | sairam | pct_churn | saldo_medio |
|---|---|---|---|---|
| 1. Zero | 3617 | 500 | 13.82 | 0.0 |
| 2. Ate 50 mil | 75 | 26 | 34.67 | 39447.53 |
| 3. 50-100 mil | 1509 | 300 | 19.88 | 83867.11 |
| 4. 100-150 mil | 3830 | 987 | 25.77 | 123693.73 |
| 5. 150 mil ou mais | 969 | 224 | 23.12 | 166767.67 |

| status | clientes | saldo_medio | saldo_mediano |
|---|---|---|---|
| Permaneceu | 7963 | 72745.3 | 90616.64 |
| Saiu | 2037 | 91108.54 | 109500.0 |

## 07 · Número de produtos
| qtd_produtos | clientes | sairam | pct_churn |
|---|---|---|---|
| 1 | 5084 | 1409 | 27.71 |
| 2 | 4590 | 348 | 7.58 |
| 3 | 266 | 220 | 82.71 |
| 4 | 60 | 60 | 100.0 |

## 08 · Ativos x inativos
| status_cliente | clientes | sairam | pct_churn |
|---|---|---|---|
| Inativo | 4849 | 1302 | 26.85 |
| Ativo | 5151 | 735 | 14.27 |

## 09 · Credit score
| faixa_credit_score | clientes | sairam | pct_churn | score_medio |
|---|---|---|---|---|
| 1. Ruim (350-579) | 2362 | 520 | 22.02 | 522.0 |
| 2. Regular (580-669) | 3331 | 685 | 20.56 | 626.1 |
| 3. Bom (670-739) | 2428 | 452 | 18.62 | 701.9 |
| 4. Muito bom (740-799) | 1224 | 252 | 20.59 | 766.2 |
| 5. Excelente (800-850) | 655 | 128 | 19.54 | 831.4 |

## 10 · Salário estimado
| status | clientes | salario_medio | salario_mediano | desvio_padrao |
|---|---|---|---|---|
| Permaneceu | 7963 | 99738.39 | 99248.9 | 57405.59 |
| Saiu | 2037 | 101465.68 | 102283.9 | 57912.42 |

## 11 · Extra: país x saldo zero
| pais | tem_saldo | clientes | pct_churn |
|---|---|---|---|
| France | Com saldo | 2596 | 18.22 |
| France | Saldo zero | 2418 | 13.94 |
| Germany | Com saldo | 2509 | 32.44 |
| Spain | Com saldo | 1278 | 19.56 |
| Spain | Saldo zero | 1199 | 13.59 |

## 12 · Extra: Parquet particionado (CTAS)
Mesma pergunta 3 nas duas tabelas. **Dados verificados: 538,67 KB no CSV x 1,61 KB no Parquet
(335 vezes menos)**. Resultado idêntico:

| pais | pct_churn |
|---|---|
| Germany | 32.44 |
| Spain | 16.67 |
| France | 16.15 |

## 13 · Extra: perfis de risco
| perfil | clientes | sairam | pct_churn |
|---|---|---|---|
| 1. Alemanha, 40-59 anos, inativo | 560 | 341 | 60.89 |
| 2. Outros paises, 40-59 anos, inativo | 1209 | 492 | 40.69 |
| 3. Demais clientes | 6702 | 1162 | 17.34 |
| 4. Menos de 40 anos, ativo, 2 produtos | 1529 | 42 | 2.75 |
