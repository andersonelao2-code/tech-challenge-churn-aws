-- 4. Existe diferença significativa de churn entre gêneros?
-- 4a) Taxa por gênero
SELECT
    gender                                        AS genero,
    COUNT(*)                                      AS clientes,
    SUM(churn)                                    AS sairam,
    ROUND(100 * AVG(CAST(churn AS DOUBLE)), 2)       AS pct_churn
FROM churn_db.clientes
GROUP BY gender
ORDER BY pct_churn DESC;

-- Obs. Athena/Trino: contas em DOUBLE (CAST / 1E0). Com literal decimal (1.0) o Trino
--      mantém a escala do literal e 1.0 / 4543 vira 0.0.
-- 4b) Teste de significância calculado no próprio Athena:
--     teste z de duas proporções (equivalente ao qui-quadrado 2x2: qui2 = z^2).
--     |z| > 1,96  => diferença significativa a 5%.
WITH g AS (
    SELECT
        SUM(CASE WHEN gender = 'Female' THEN 1 ELSE 0 END)     AS n_f,
        SUM(CASE WHEN gender = 'Female' THEN churn ELSE 0 END) AS c_f,
        SUM(CASE WHEN gender = 'Male'   THEN 1 ELSE 0 END)     AS n_m,
        SUM(CASE WHEN gender = 'Male'   THEN churn ELSE 0 END) AS c_m
    FROM churn_db.clientes
), p AS (
    SELECT
        n_f, n_m,
        CAST(c_f AS DOUBLE) / n_f               AS p_f,
        CAST(c_m AS DOUBLE) / n_m               AS p_m,
        CAST(c_f + c_m AS DOUBLE) / (n_f + n_m) AS p_geral
    FROM g
)
SELECT
    ROUND(100 * p_f, 2)                                       AS pct_churn_feminino,
    ROUND(100 * p_m, 2)                                       AS pct_churn_masculino,
    ROUND(100 * (p_f - p_m), 2)                               AS diferenca_pp,
    ROUND((p_f - p_m) / SQRT(p_geral * (1 - p_geral) * (1E0 / n_f + 1E0 / n_m)), 2) AS estatistica_z,
    ROUND(POWER((p_f - p_m) / SQRT(p_geral * (1 - p_geral) * (1E0 / n_f + 1E0 / n_m)), 2), 2) AS qui_quadrado,
    CASE WHEN ABS((p_f - p_m) / SQRT(p_geral * (1 - p_geral) * (1E0 / n_f + 1E0 / n_m))) > 1.96
         THEN 'Significativa (p < 0,05)' ELSE 'Nao significativa' END AS conclusao
FROM p;
