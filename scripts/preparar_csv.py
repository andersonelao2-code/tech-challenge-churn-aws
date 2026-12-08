"""Prepara o CSV para o Athena: converte quebras de linha Windows (CRLF) para Unix (LF).

Por quê: o CSV distribuído no Tech Challenge usa CRLF. A SerDe de texto do Athena
(LazySimpleSerDe) quebra as linhas só no '\n', então o '\r' fica grudado na última
coluna e `churn` ("0\r") vira NULL. Este script gera a versão que vai para o S3.

Uso: python scripts/preparar_csv.py "caminho/Bank Customer Churn Prediction.csv"
Saída: data/raw/bank_customer_churn.csv
"""
import sys, pathlib

raiz = pathlib.Path(__file__).resolve().parent.parent
origem = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else raiz / "data" / "raw" / "Bank Customer Churn Prediction.csv"
destino = raiz / "data" / "raw" / "bank_customer_churn.csv"

bruto = origem.read_bytes()
limpo = bruto.replace(b"\r\n", b"\n")
destino.write_bytes(limpo)
linhas = limpo.count(b"\n")
print(f"{origem.name}: {bruto.count(b'\r\n')} quebras CRLF convertidas -> {destino} ({linhas} linhas, {len(limpo)} bytes)")
