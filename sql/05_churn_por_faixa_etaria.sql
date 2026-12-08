-- 5. Quais são as faixas etárias com maior índice de churn?
SELECT
    CASE
        WHEN age < 30 THEN '1. 18-29'
        WHEN age < 40 THEN '2. 30-39'
        WHEN age < 50 THEN '3. 40-49'
        WHEN age < 60 THEN '4. 50-59'
        WHEN age < 70 THEN '5. 60-69'
        ELSE               '6. 70+'
    END                                           AS faixa_etaria,
    COUNT(*)                                      AS clientes,
    SUM(churn)                                    AS sairam,
    ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)       AS pct_churn
FROM churn_db.clientes
GROUP BY 1
ORDER BY pct_churn DESC;
