-- Consultas de negocio sobre la tabla "ventas" (base de datos data/ventas.db)
-- Cada consulta responde una pregunta real que haria un gerente de retail.

-- 1. Ingresos totales y numero de ordenes por mes
SELECT
    strftime('%Y-%m', InvoiceDate) AS mes,
    ROUND(SUM(Quantity * UnitPrice), 2) AS ingresos,
    COUNT(DISTINCT InvoiceNo) AS num_ordenes
FROM ventas
GROUP BY mes
ORDER BY mes;

-- 2. Top 10 productos por ingresos
SELECT
    Description AS producto,
    ROUND(SUM(Quantity * UnitPrice), 2) AS ingresos,
    SUM(Quantity) AS unidades_vendidas
FROM ventas
GROUP BY producto
ORDER BY ingresos DESC
LIMIT 10;

-- 3. Top 10 clientes por monto total comprado
SELECT
    CustomerID,
    Country,
    ROUND(SUM(Quantity * UnitPrice), 2) AS total_comprado,
    COUNT(DISTINCT InvoiceNo) AS num_ordenes
FROM ventas
GROUP BY CustomerID
ORDER BY total_comprado DESC
LIMIT 10;

-- 4. Ingresos por pais (top 10)
SELECT
    Country,
    ROUND(SUM(Quantity * UnitPrice), 2) AS ingresos,
    COUNT(DISTINCT CustomerID) AS num_clientes
FROM ventas
GROUP BY Country
ORDER BY ingresos DESC
LIMIT 10;

-- 5. Tasa de clientes recurrentes (compraron mas de una vez) vs. clientes de una sola compra
SELECT
    CASE WHEN num_ordenes > 1 THEN 'Recurrente' ELSE 'Compra unica' END AS tipo_cliente,
    COUNT(*) AS num_clientes
FROM (
    SELECT CustomerID, COUNT(DISTINCT InvoiceNo) AS num_ordenes
    FROM ventas
    GROUP BY CustomerID
) sub
GROUP BY tipo_cliente;
