# Roteiro do vídeo (máx. 5 min) — Grupo 64

O edital exige mostrar: **bucket S3 com o dataset**, **banco criado no Athena** e **código SQL**.
Grave a tela do console (OBS ou Xbox Game Bar: Win+Alt+R). Sugestão de divisão: Anderson grava a
parte AWS, Pricilla apresenta resultados (ou o contrário).

| Tempo | Tela | Fala (resumo) |
|---|---|---|
| 0:00–0:20 | Slide 1 | Somos o Grupo 64 (Anderson e Pricilla). Pergunta: por que o cliente vai embora? Pipeline na AWS com S3 e Athena. |
| 0:20–0:45 | Slide 3 | Arquitetura: CSV → S3 → catálogo → Athena. Dado fica no S3, a tabela é metadado, pago por dado lido. |
| 0:45–1:20 | **Console S3** | Mostrar o bucket `tc-fase3-churn-grupo64-2026`, a pasta `raw/bank_churn/` e o CSV. Comentar a correção de CRLF (slide 7). |
| 1:20–2:10 | **Console Athena** | Painel com `churn_db.clientes` e colunas. Mostrar o `CREATE EXTERNAL TABLE` (LOCATION no S3, skip header) e rodar a validação: 10.000 linhas, 0 nulos. |
| 2:10–2:50 | **Athena** | Rodar 2 ou 3 queries ao vivo: 03 (país), 04 (gênero com teste z no SQL), 07 (produtos). Mostrar a aba Consultas recentes com todas as execuções. |
| 2:50–4:15 | Slides 8–16 | Respostas, ~10 s cada: 20,4% de churn · Alemanha 32% · mulheres 25% x 16% (significativo) · 50–59 anos 56% · saldo maior sai mais · 2 produtos 7,6%, 3–4 produtos 86% · inativos 2x · crédito e salário não pesam. |
| 4:15–4:35 | Slide 17 ou 18 | Parquet: o Athena leu 538,67 KB no CSV e 1,61 KB no Parquet (335x menos) **ou** perfis de 3% a 61%. |
| 4:35–5:00 | Slide 19 | Quatro ações: reativar inativos, segundo produto, foco 40–59, plano Alemanha. Encerramento. |

Dica: ensaie com cronômetro. Se passar de 5:00, corte a parte do slide 17/18 primeiro.

Sem acesso ao console na hora de gravar? Os slides 4 a 6 têm os prints reais (S3, Glue, Athena).
