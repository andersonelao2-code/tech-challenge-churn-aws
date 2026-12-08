-- 6. Clientes com maior saldo tendem a sair mais ou menos do banco?
-- 6a) Churn por faixa de saldo (36% da base tem saldo zero: faixa própria)
SELECT
    CASE
        WHEN balance = 0       THEN '1. Zero'
        WHEN balance < 50000   THEN '2. Ate 50 mil'
        WHEN balance < 100000  THEN '3. 50-100 mil'
        WHEN balance < 150000  THEN '4. 100-150 mil'
        ELSE                        '5. 150 mil ou mais'
    END                                           AS faixa_saldo,
    COUNT(*)                                      AS clientes,
    SUM(churn)                                    AS sairam,
    ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)       AS pct_churn,
    ROUND(AVG(balance), 2)                        AS saldo_medio
FROM churn_db.clientes
GROUP BY 1
ORDER BY 1;

-- 6b) Saldo médio de quem saiu x quem ficou
SELECT
    CASE WHEN churn = 1 THEN 'Saiu' ELSE 'Permaneceu' END AS status,
    COUNT(*)                                      AS clientes,
    ROUND(AVG(balance), 2)                        AS saldo_medio,
    ROUND(APPROX_PERCENTILE(balance, 0.5), 2)     AS saldo_mediano
FROM churn_db.clientes
GROUP BY 1
ORDER BY 1;
