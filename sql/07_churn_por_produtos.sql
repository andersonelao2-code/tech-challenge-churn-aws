-- 7. Qual é a relação entre o número de produtos e o churn?
SELECT
    products_number                               AS qtd_produtos,
    COUNT(*)                                      AS clientes,
    SUM(churn)                                    AS sairam,
    ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)       AS pct_churn
FROM churn_db.clientes
GROUP BY products_number
ORDER BY products_number;
