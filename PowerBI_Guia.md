# Guia de Implementação no Power BI

Este guia contém tudo o que você precisa para pegar o banco de dados `ecommerce.db` que acabamos de gerar e transformá-lo em um dashboard avançado.

## Passo 1: Conexão com o SQLite
Como o Power BI não tem um conector nativo "padrão" para o SQLite no menu principal, siga estes passos:
1. Instale o **ODBC Driver for SQLite** (pode ser baixado gratuitamente em http://www.ch-werner.de/sqliteodbc/).
2. No Windows, abra o "Configurar Fontes de Dados ODBC (64 bits)".
3. Vá na aba "DSN de Sistema" e clique em "Adicionar...". Escolha "SQLite3 ODBC Driver".
4. Dê o nome de `MeuEcommerce` e no campo "Database Name", clique em Browse e selecione o seu arquivo `ecommerce.db` (na pasta `Projeto_linkedin`).
5. No Power BI, vá em **Obter Dados > Mais... > ODBC**. Selecione a fonte `MeuEcommerce` e importe todas as 5 tabelas.

## Passo 2: Relacionamentos (Modelagem de Dados)
Vá para a aba "Modelo" no Power BI e certifique-se de que os relacionamentos estão assim (formato Star Schema):
* `fato_vendas[id_cliente]` -> `dim_clientes[id_cliente]` (1 para Vários)
* `fato_vendas[id_produto]` -> `dim_produtos[id_produto]` (1 para Vários)
* `fato_vendas[id_canal]` -> `dim_canais[id_canal]` (1 para Vários)
* `fato_vendas[data_venda]` -> `dim_tempo[data]` (1 para Vários)

*Importante: O filtro cruzado deve ser "Único" da Dimensão filtrando a Fato.*

## Passo 3: Criando as Medidas DAX
Vá para a aba "Relatório", clique com o botão direito em `fato_vendas` e escolha **Nova Medida**. Crie as seguintes medidas copiando e colando os códigos:

**1. Receita Bruta Total:**
```dax
Receita Total = SUM(fato_vendas[valor_venda_total])
```

**2. Custo Total:**
```dax
Custo Total = SUM(fato_vendas[valor_custo_total])
```

**3. Lucro Bruto:**
```dax
Lucro Bruto = [Receita Total] - [Custo Total]
```

**4. Margem de Lucro (%):**
```dax
Margem de Lucro = DIVIDE([Lucro Bruto], [Receita Total], 0)
```
*(Não se esqueça de formatar essa medida como Porcentagem % no menu superior).*

**5. Total de Pedidos:**
```dax
Qtd Pedidos = DISTINCTCOUNT(fato_vendas[id_venda])
```

**6. Ticket Médio:**
```dax
Ticket Médio = DIVIDE([Receita Total], [Qtd Pedidos], 0)
```

**7. Inteligência de Tempo (MoM - Month over Month):**
```dax
Receita Mês Anterior = CALCULATE([Receita Total], PREVIOUSMONTH(dim_tempo[data]))

Crescimento Receita MoM = DIVIDE([Receita Total] - [Receita Mês Anterior], [Receita Mês Anterior], 0)
```

## Passo 4: Construindo os Visuais (Baseados no Dashboard da Clínica)
*   **Visão Executiva (Cartões Superiores):** Crie cartões (Cards) individuais para Receita Total, Lucro Bruto, Margem, Qtd Pedidos e Ticket Médio.
*   **Faturamento ao longo do tempo (Gráfico de Linha):**
    *   Eixo X: `dim_tempo[mes]` (ou Nome do Mês)
    *   Eixo Y: `[Receita Total]`
    *   *Nota: Aqui você verá claramente o pico na Black Friday e Natal que geramos.*
*   **Receita por Estado (Gráfico de Barras):**
    *   Eixo X/Y: `dim_clientes[estado]` e `[Receita Total]`.
*   **Status de Entrega (Gráfico de Pizza/Rosca):**
    *   Legenda: `fato_vendas[status_pedido]`
    *   Valores: `[Qtd Pedidos]`
*   **Filtros (Segmentação de Dados):**
    *   Adicione filtros na lateral esquerda (Slicers) para `dim_tempo[ano]`, `dim_produtos[categoria]`, `dim_canais[nome]`.
