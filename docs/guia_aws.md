# Guia passo a passo na AWS (console, sem linha de comando)

> **Status (08/12/2026): executado na conta do grupo.** Bucket `tc-fase3-churn-grupo64-2026` em
> us-east-2, resultados em `results/athena/resultados_athena.md`, prints em `docs/evidencias/`.
> Este guia serve para repetir tudo em outra conta (ex.: AWS Academy).

Tempo estimado: 20 minutos. Custo: centavos (o Athena cobra US$ 5 por TB escaneado e cada
query aqui lê menos de 1 MB). Use a mesma região em todos os passos. Conta nova no **plano gratuito**
(Free plan) fica presa à região do projeto: na nossa foi **us-east-2 (Ohio)**. Se o console avisar
"Região indisponível", clique em "Retorne para Estados Unidos (Ohio)".

Se for AWS Academy / Learner Lab: inicie o lab ("Start Lab"), espere a bolinha ficar verde e
clique em "AWS" para abrir o console. As permissões do lab já incluem S3 e Athena.

> Durante os passos, tire os prints marcados com 📸 e salve em `docs/evidencias/` com o nome
> indicado. A apresentação os insere sozinha quando roda `python scripts/montar_apresentacao.py`.

## 1. Criar o bucket no S3

1. Console → **S3** → **Create bucket**.
2. Nome: `tc-fase3-churn-grupo64-2026` (o que usamos; numa conta nova, troque o sufixo, porque o
   nome precisa ser único no mundo).
3. Região do projeto (us-east-2), resto padrão (Block all public access **ligado**) → **Create bucket**.

## 2. Subir o dataset

1. Abra o bucket → **Create folder** `raw` → dentro dela, **Create folder** `bank_churn`.
2. Dentro de `raw/bank_churn/`, **Upload** do arquivo `data/raw/bank_customer_churn.csv`
   (o que passou por `scripts/preparar_csv.py`, **não** o CSV original com CRLF).
3. Crie também a pasta `athena-results/` na raiz do bucket (onde o Athena grava os resultados).

📸 `01_bucket_s3.png`: o bucket aberto em `raw/bank_churn/` mostrando o CSV e o tamanho.

## 3. Configurar o Athena

1. Console → **Athena** → **Launch query editor**.
2. Se aparecer o aviso de "query result location": **Edit settings** →
   `s3://tc-fase3-churn-grupo64-2026/athena-results/` → **Save**.
3. Workgroup: `primary`. Engine: Athena SQL (Trino).

## 4. Criar o banco e a tabela

1. Abra `sql/00_criar_banco_e_tabela.sql` (se o bucket tiver outro nome, troque
   `tc-fase3-churn-grupo64-2026` pelo nome dele).
2. No editor, cole e rode **um comando por vez** (o editor roda uma instrução por execução):
   `CREATE DATABASE` → `CREATE EXTERNAL TABLE` → `SELECT` de validação.
3. A validação deve mostrar `linhas = 10000` e **zero** em todas as colunas `_nulo`.
   Se `churn_nulo` der 10000, o CSV subido foi o original com CRLF: refaça o passo 2.

📸 `02_athena_banco_tabela.png`: painel esquerdo com o banco `churn_db` e a tabela
`clientes` expandida (colunas e tipos), com a query de validação e o resultado.

## 5. Rodar as perguntas

Rode `sql/01` a `sql/11` e `sql/13`, um comando por vez, e confira cada resultado com
`results/metrics/respostas_referencia.md` (medianas podem variar centavos).

📸 `03_athena_query.png`: uma query com o resultado, por exemplo a 04 (teste de
significância) ou a 13 (perfis de risco).

Dica: a aba **Consultas recentes** do Athena lista todas as queries executadas, com status e dados
verificados. Vale mostrar no vídeo.

## 6. Extra: Parquet (opcional, vale mostrar no vídeo)

Rode o CTAS de `sql/12_extra_parquet_particionado.sql`. Depois rode a
query de país nas duas tabelas e compare **Data scanned** (aparece abaixo do resultado).

## 7. Depois da entrega

Conta pessoal: apague o bucket (Empty → Delete) para não acumular nada. Learner Lab: não precisa.

## Custo e segurança na conta pessoal

- Athena: US$ 5 por TB lido, mínimo de 10 MB por query. 100 execuções aqui ≈ 1 GB ≈ US$ 0,005.
- S3: 0,5 MB armazenado custa frações de centavo por mês.
- Plano gratuito (Free plan): a AWS não cobra nada, só consome os créditos da conta nova. No plano pago: **Billing → Budgets → Create budget** de US$ 1 com alerta por e-mail.
- Nunca deixe o bucket público e nunca coloque chaves de acesso (access key) no repositório.
