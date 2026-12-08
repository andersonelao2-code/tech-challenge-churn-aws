-- 10. Compare o salário estimado médio entre clientes que saíram e os que permaneceram.
SELECT
    CASE WHEN churn = 1 THEN 'Saiu' ELSE 'Permaneceu' END AS status,
    COUNT(*)                                      AS clientes,
    ROUND(AVG(estimated_salary), 2)               AS salario_medio,
    ROUND(APPROX_PERCENTILE(estimated_salary, 0.5), 2) AS salario_mediano,
    ROUND(STDDEV_SAMP(estimated_salary), 2)       AS desvio_padrao
FROM churn_db.clientes
GROUP BY 1
ORDER BY 1;
