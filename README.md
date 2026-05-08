# E-Commerce Data Analytics: SQL & Power BI Portfolio Project

Este é um projeto completo de Engenharia e Análise de Dados desenvolvido do zero para simular um cenário real de e-commerce, incluindo a geração de dados com sazonalidade, modelagem dimensional e consultas analíticas avançadas.

## 🎯 Objetivo do Projeto
Demonstrar a capacidade de:
1. **Engenharia de Dados:** Criar scripts em Python para gerar conjuntos de dados realistas.
2. **Modelagem de Dados:** Construir um banco de dados relacional baseado em um *Star Schema* (Tabelas Fato e Dimensões).
3. **Análise SQL Avançada:** Extrair *insights* complexos de negócios (sazonalidade, retenção, rankings) utilizando *Window Functions* e CTEs.
4. **Data Visualization:** (Via Power BI - *Instruções Inclusas*) Construir um dashboard executivo focado em tomada de decisão.

## 🛠️ Tecnologias Utilizadas
*   **Python:** `pandas`, `numpy`, `Faker`, `sqlite3`
*   **Banco de Dados:** SQLite (leve e portátil)
*   **Análise:** SQL Standard (com Window Functions)
*   **BI:** Power BI (via conexão ODBC)

## 📁 Estrutura de Arquivos
*   `gerador_dados.py`: Script Python responsável por criar os dados fictícios, aplicando regras de negócio e **sazonalidade** (ex: aumento de vendas na Black Friday).
*   `ecommerce.db`: O banco de dados gerado (SQLite) contendo o Star Schema.
*   `analises_avancadas.sql`: Queries com CTEs, `LAG`, `ROW_NUMBER`, `DENSE_RANK` respondendo a perguntas de negócio.
*   `PowerBI_Guia.md`: Documentação com as fórmulas DAX e instruções de montagem do dashboard.
*   `requirements.txt`: Dependências do Python.

## 📈 Modelagem de Dados (Star Schema)
O banco foi modelado em um esquema estrela para otimizar o desempenho em ferramentas de BI:
*   **Fato:** `fato_vendas`
*   **Dimensões:** `dim_tempo` (Time Intelligence), `dim_produtos`, `dim_clientes`, `dim_canais`.

## 🚀 Como Executar Localmente
1. Clone este repositório.
2. Instale as dependências: `pip install -r requirements.txt`
3. Execute o gerador: `python gerador_dados.py` (Isso recriará o banco `ecommerce.db`).
4. Abra seu cliente SQL favorito (ex: DBeaver, VSCode SQLite) e rode as queries de `analises_avancadas.sql`.
5. Siga o arquivo `PowerBI_Guia.md` para conectar os dados no Power BI e construir o dashboard.
