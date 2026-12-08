-- 1. Quantos clientes estão presentes no dataset?
SELECT
    COUNT(*)                    AS total_linhas,
    COUNT(DISTINCT customer_id) AS clientes_distintos
FROM churn_db.clientes;
