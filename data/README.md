# data/

**Nada aqui é versionado** (mesma regra da Fase 2): o `.gitignore` bloqueia o conteúdo
destas pastas.

| Pasta | Conteúdo |
|---|---|
| `raw/` | `bank_customer_churn.csv`: o CSV do Tech Challenge com as quebras de linha convertidas para LF. **É este que vai para o S3** |
| `processed/` | `bank_churn_parquet/`: a mesma tabela em Parquet particionado por país, gerada por `scripts/validar_local.py` para medir o ganho de storage |

## Como obter

1. Baixe o arquivo **"Bank Customer Churn Prediction.csv"** do material da Fase 3 na plataforma
   FIAP (mesma base pública do Kaggle "Bank Customer Churn Dataset").
2. Rode `python scripts/preparar_csv.py "caminho/Bank Customer Churn Prediction.csv"`.

Checksums SHA-256:

```
90f6625c31bdfcb0cde3b94c4f3004e43795e382921d0a5be67c4bd490b38818  Bank Customer Churn Prediction.csv (original, CRLF)
94b7a6206c533e124bbf7266f69a88dbd7d5c031384a736dfbe2808cd9edf284  bank_customer_churn.csv (convertido, LF)
```

## Por que converter

O CSV original termina cada linha com `\r\n` (padrão Windows). A SerDe de texto do Athena separa
linhas só pelo `\n`, então o `\r` fica colado no último campo: `churn` chega como `"0\r"`, não
converte para INT e vira **NULL nas 10.000 linhas**. A query de validação em
`sql/00_criar_banco_e_tabela.sql` detecta isso (`churn_nulo`).
