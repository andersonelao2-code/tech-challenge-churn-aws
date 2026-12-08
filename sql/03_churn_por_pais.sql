-- 3. Qual a taxa de churn por país?
SELECT
    country                                       AS pais,
    COUNT(*)                                      AS clientes,
    SUM(churn)                                    AS sairam,
    ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)       AS pct_churn
FROM churn_db.clientes
GROUP BY country
ORDER BY pct_churn DESC;
