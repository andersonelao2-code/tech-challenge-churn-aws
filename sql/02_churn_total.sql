-- 2. Qual a porcentagem de churn total?
SELECT
    COUNT(*)                                                  AS total_clientes,
    SUM(churn)                                                AS clientes_que_sairam,
    ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)                   AS pct_churn
FROM churn_db.clientes;
