-- 13 (extra). Síntese: combinando os fatores que mais pesaram nas perguntas 3, 5, 7 e 8,
-- qual o churn dos perfis de maior e de menor risco?
SELECT
    perfil,
    COUNT(*)                                  AS clientes,
    SUM(churn)                                AS sairam,
    ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)   AS pct_churn
FROM (
    SELECT churn,
        CASE
            WHEN country = 'Germany' AND age BETWEEN 40 AND 59 AND active_member = 0
                THEN '1. Alemanha, 40-59 anos, inativo'
            WHEN age BETWEEN 40 AND 59 AND active_member = 0
                THEN '2. Outros paises, 40-59 anos, inativo'
            WHEN products_number = 2 AND active_member = 1 AND age < 40
                THEN '4. Menos de 40 anos, ativo, 2 produtos'
            ELSE '3. Demais clientes'
        END AS perfil
    FROM churn_db.clientes
) t
GROUP BY perfil
ORDER BY perfil;
