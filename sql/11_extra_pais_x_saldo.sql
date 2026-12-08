-- 11 (extra). Achado: o efeito "saldo" se mistura com o efeito "país"?
-- Na Alemanha não existe cliente com saldo zero, nos outros países ~48% tem saldo zero.
SELECT
    country                                                   AS pais,
    CASE WHEN balance = 0 THEN 'Saldo zero' ELSE 'Com saldo' END AS tem_saldo,
    COUNT(*)                                                  AS clientes,
    ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)                   AS pct_churn
FROM churn_db.clientes
GROUP BY 1, 2
ORDER BY 1, 2;
