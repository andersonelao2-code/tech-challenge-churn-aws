-- 9. Existe alguma relação entre crédito e churn? (churn médio por faixa de credit_score)
-- Faixas inspiradas na escala FICO (350-850)
SELECT
    CASE
        WHEN credit_score < 580 THEN '1. Ruim (350-579)'
        WHEN credit_score < 670 THEN '2. Regular (580-669)'
        WHEN credit_score < 740 THEN '3. Bom (670-739)'
        WHEN credit_score < 800 THEN '4. Muito bom (740-799)'
        ELSE                         '5. Excelente (800-850)'
    END                                           AS faixa_credit_score,
    COUNT(*)                                      AS clientes,
    SUM(churn)                                    AS sairam,
    ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)       AS pct_churn,
    ROUND(AVG(credit_score), 1)                   AS score_medio
FROM churn_db.clientes
GROUP BY 1
ORDER BY 1;
