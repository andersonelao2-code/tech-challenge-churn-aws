-- 8. Clientes ativos têm menor probabilidade de churn?
SELECT
    CASE WHEN active_member = 1 THEN 'Ativo' ELSE 'Inativo' END AS status_cliente,
    COUNT(*)                                      AS clientes,
    SUM(churn)                                    AS sairam,
    ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)       AS pct_churn
FROM churn_db.clientes
GROUP BY 1
ORDER BY pct_churn DESC;
