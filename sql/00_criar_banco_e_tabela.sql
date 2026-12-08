-- =====================================================================
-- Tech Challenge Fase 3 - Análise de Churn de Clientes Bancários (AWS)
-- 00 - Criação do banco e da tabela no Athena
-- Pré-requisito: CSV (quebras de linha LF) em s3://tc-fase3-churn-grupo64-2026/raw/bank_churn/
-- =====================================================================

CREATE DATABASE IF NOT EXISTS churn_db
COMMENT 'Tech Challenge Fase 3 - churn de clientes bancarios';

CREATE EXTERNAL TABLE IF NOT EXISTS churn_db.clientes (
    customer_id      BIGINT  COMMENT 'Identificador do cliente',
    credit_score     INT     COMMENT 'Score de credito (350-850)',
    country          STRING  COMMENT 'Pais (France, Germany, Spain)',
    gender           STRING  COMMENT 'Genero (Male, Female)',
    age              INT     COMMENT 'Idade em anos',
    tenure           INT     COMMENT 'Anos como cliente (0-10)',
    balance          DOUBLE  COMMENT 'Saldo em conta',
    products_number  INT     COMMENT 'Quantidade de produtos contratados (1-4)',
    credit_card      INT     COMMENT '1 = possui cartao de credito',
    active_member    INT     COMMENT '1 = cliente ativo',
    estimated_salary DOUBLE  COMMENT 'Salario estimado',
    churn            INT     COMMENT '1 = cliente saiu do banco'
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
LINES TERMINATED BY '\n'
STORED AS TEXTFILE
LOCATION 's3://tc-fase3-churn-grupo64-2026/raw/bank_churn/'
TBLPROPERTIES ('skip.header.line.count' = '1');

-- Validação da carga: 10.000 linhas e nenhum NULL nas colunas numéricas
SELECT
    COUNT(*)                                   AS linhas,
    COUNT(*) - COUNT(churn)                    AS churn_nulo,
    COUNT(*) - COUNT(credit_score)             AS credit_score_nulo,
    COUNT(*) - COUNT(estimated_salary)         AS salario_nulo
FROM churn_db.clientes;
