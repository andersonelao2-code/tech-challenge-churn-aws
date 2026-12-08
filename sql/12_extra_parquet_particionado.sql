-- 12 (extra - Big Data Storage Structures). Converte o CSV para Parquet (colunar,
-- comprimido com Snappy) particionado por país. No Athena você paga por dado
-- escaneado: Parquet lê só as colunas usadas e a partição filtrada.
CREATE TABLE churn_db.clientes_parquet
WITH (
    format              = 'PARQUET',
    write_compression   = 'SNAPPY',
    external_location   = 's3://tc-fase3-churn-grupo64-2026/curated/bank_churn_parquet/',
    partitioned_by      = ARRAY['country']
) AS
SELECT customer_id, credit_score, gender, age, tenure, balance, products_number,
       credit_card, active_member, estimated_salary, churn,
       country            -- coluna de partição precisa ser a última
FROM churn_db.clientes;

-- Mesma pergunta 3 na tabela Parquet: compare "Dados escaneados" no Athena com a do CSV
SELECT country AS pais, ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2) AS pct_churn
FROM churn_db.clientes_parquet
GROUP BY country
ORDER BY pct_churn DESC;
