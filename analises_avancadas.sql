-- =====================================================================
-- PROJETO E-COMMERCE ANALYTICS: Consultas Avançadas (SQL)
-- =====================================================================

-- 1. ANÁLISE DE SAZONALIDADE: Crescimento de Vendas Mês a Mês (MoM - Month over Month)
-- Utiliza CTE e a Window Function LAG() para comparar a receita do mês atual com o mês anterior.
WITH ReceitaMensal AS (
    SELECT 
        t.ano,
        t.mes,
        SUM(f.valor_venda_total) AS receita_total
    FROM fato_vendas f
    JOIN dim_tempo t ON f.data_venda = t.data
    WHERE f.status_pedido = 'Entregue'
    GROUP BY t.ano, t.mes
)
SELECT 
    ano,
    mes,
    receita_total,
    LAG(receita_total) OVER (ORDER BY ano, mes) AS receita_mes_anterior,
    ROUND(((receita_total - LAG(receita_total) OVER (ORDER BY ano, mes)) / LAG(receita_total) OVER (ORDER BY ano, mes)) * 100, 2) AS crescimento_percentual_mom
FROM ReceitaMensal;


-- 2. RANKING DE CLIENTES: Top 3 Clientes por Estado (Maior Volume de Compras)
-- Utiliza a Window Function DENSE_RANK() particionada por estado.
WITH GastoClienteEstado AS (
    SELECT 
        c.estado,
        c.nome AS cliente_nome,
        SUM(f.valor_venda_total) AS total_gasto
    FROM fato_vendas f
    JOIN dim_clientes c ON f.id_cliente = c.id_cliente
    WHERE f.status_pedido = 'Entregue'
    GROUP BY c.estado, c.nome
),
RankingClientes AS (
    SELECT 
        estado,
        cliente_nome,
        total_gasto,
        DENSE_RANK() OVER (PARTITION BY estado ORDER BY total_gasto DESC) AS rank_estado
    FROM GastoClienteEstado
)
SELECT * 
FROM RankingClientes
WHERE rank_estado <= 3
ORDER BY estado, rank_estado;


-- 3. ANÁLISE DE RETENÇÃO/PRIMEIRA COMPRA: Identificando a primeira compra de cada cliente
-- Utiliza ROW_NUMBER() para identificar a ordem cronológica das compras de um cliente.
WITH HistoricoCompras AS (
    SELECT 
        f.id_cliente,
        c.nome,
        f.data_venda,
        f.valor_venda_total,
        ROW_NUMBER() OVER (PARTITION BY f.id_cliente ORDER BY f.data_venda ASC) AS numero_compra
    FROM fato_vendas f
    JOIN dim_clientes c ON f.id_cliente = c.id_cliente
    WHERE f.status_pedido = 'Entregue'
)
SELECT 
    id_cliente,
    nome,
    data_venda AS data_primeira_compra,
    valor_venda_total AS valor_primeira_compra
FROM HistoricoCompras
WHERE numero_compra = 1
LIMIT 10; -- Mostrando apenas os 10 primeiros para simplificar visualização


-- 4. DESEMPENHO DE PRODUTOS: Top 5 Produtos mais lucrativos na Black Friday (Novembro)
-- Calcula o Lucro (Receita - Custo) focado em um período sazonal específico.
SELECT 
    p.nome AS produto_nome,
    p.categoria,
    SUM(f.valor_venda_total) AS receita_total,
    SUM(f.valor_custo_total) AS custo_total,
    SUM(f.valor_venda_total - f.valor_custo_total) AS lucro_total,
    ROUND((SUM(f.valor_venda_total - f.valor_custo_total) / SUM(f.valor_venda_total)) * 100, 2) AS margem_lucro_percentual
FROM fato_vendas f
JOIN dim_produtos p ON f.id_produto = p.id_produto
JOIN dim_tempo t ON f.data_venda = t.data
WHERE f.status_pedido = 'Entregue' 
  AND t.mes = 11 -- Novembro (Black Friday)
GROUP BY p.nome, p.categoria
ORDER BY lucro_total DESC
LIMIT 5;
