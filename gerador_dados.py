import sqlite3
import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta
import os

# Configurações
Faker.seed(42)
np.random.seed(42)
fake = Faker('pt_BR')
DB_NAME = 'ecommerce.db'
NUM_CLIENTES = 1000
NUM_VENDAS = 15000
DATA_INICIO = datetime(2023, 1, 1)
DATA_FIM = datetime(2023, 12, 31)

def gerar_dim_tempo(start_date, end_date):
    print("Gerando dim_tempo...")
    date_range = pd.date_range(start=start_date, end=end_date)
    df_tempo = pd.DataFrame({'data': date_range})
    df_tempo['data'] = df_tempo['data'].dt.date
    df_tempo['ano'] = date_range.year
    df_tempo['mes'] = date_range.month
    df_tempo['trimestre'] = date_range.quarter
    df_tempo['dia_semana'] = date_range.dayofweek
    dias_pt = {'Monday': 'Segunda-feira', 'Tuesday': 'Terça-feira', 'Wednesday': 'Quarta-feira', 'Thursday': 'Quinta-feira', 'Friday': 'Sexta-feira', 'Saturday': 'Sábado', 'Sunday': 'Domingo'}
    df_tempo['nome_dia'] = date_range.day_name().map(dias_pt)
    df_tempo['fim_semana'] = df_tempo['dia_semana'].isin([5, 6]).astype(int)
    
    # Sazonalidade: Black Friday (Novembro) e Natal (Dezembro)
    df_tempo['multiplicador_sazonal'] = 1.0
    df_tempo.loc[df_tempo['mes'] == 11, 'multiplicador_sazonal'] = 2.5 # Novembro vende muito mais
    df_tempo.loc[df_tempo['mes'] == 12, 'multiplicador_sazonal'] = 1.8 # Dezembro
    df_tempo.loc[df_tempo['mes'] == 1, 'multiplicador_sazonal'] = 0.7  # Janeiro fraco
    
    return df_tempo

def gerar_dim_produtos():
    print("Gerando dim_produtos...")
    categorias = [
        ('Eletrônicos', 500, 2500, 0.75),
        ('Roupas', 30, 150, 0.40),
        ('Casa e Decoração', 50, 500, 0.50),
        ('Livros', 20, 80, 0.60),
        ('Esportes', 80, 400, 0.55)
    ]
    
    produtos = []
    id_prod = 1
    for cat, min_preco, max_preco, margem_custo in categorias:
        num_itens = random.randint(15, 30)
        for _ in range(num_itens):
            preco_venda = round(random.uniform(min_preco, max_preco), 2)
            preco_custo = round(preco_venda * random.uniform(margem_custo - 0.1, margem_custo + 0.1), 2)
            produtos.append({
                'id_produto': id_prod,
                'nome': f"{cat[:-1]} {fake.word().capitalize()}",
                'categoria': cat,
                'preco_custo': preco_custo,
                'preco_venda': preco_venda
            })
            id_prod += 1
    return pd.DataFrame(produtos)

def gerar_dim_clientes(n):
    print(f"Gerando dim_clientes ({n} clientes)...")
    clientes = []
    for i in range(1, n + 1):
        genero = random.choice(['M', 'F'])
        nome = fake.name_male() if genero == 'M' else fake.name_female()
        clientes.append({
            'id_cliente': i,
            'nome': nome,
            'estado': fake.state_abbr(),
            'genero': genero,
            'data_nascimento': fake.date_of_birth(minimum_age=18, maximum_age=80)
        })
    return pd.DataFrame(clientes)

def gerar_dim_canais():
    print("Gerando dim_canais...")
    canais = [
        {'id_canal': 1, 'nome': 'Site'},
        {'id_canal': 2, 'nome': 'App Mobile'},
        {'id_canal': 3, 'nome': 'Loja Física'}
    ]
    return pd.DataFrame(canais)

def gerar_fato_vendas(df_tempo, df_produtos, df_clientes, df_canais, num_vendas):
    print(f"Gerando fato_vendas ({num_vendas} registros base com sazonalidade)...")
    
    # Probabilidades de datas baseadas no multiplicador sazonal
    prob_datas = df_tempo['multiplicador_sazonal'] / df_tempo['multiplicador_sazonal'].sum()
    datas_venda = np.random.choice(df_tempo['data'], size=num_vendas, p=prob_datas)
    
    vendas = []
    for i, dt in enumerate(datas_venda):
        cliente = df_clientes.sample(1).iloc[0]
        produto = df_produtos.sample(1).iloc[0]
        canal = df_canais.sample(1, weights=[0.6, 0.3, 0.1] if dt.month in [11, 12] else [0.4, 0.4, 0.2]).iloc[0] # App/Site bombam no fim do ano
        
        # Quantidade (Roupas vendem mais unidades por pedido que Eletrônicos)
        max_qtd = 5 if produto['categoria'] == 'Roupas' else 2
        quantidade = random.randint(1, max_qtd)
        
        status_opcoes = ['Entregue', 'Cancelado', 'Devolvido']
        # Black Friday tem um pouco mais de cancelamento/devolução
        probs_status = [0.85, 0.10, 0.05] if dt.month == 11 else [0.92, 0.05, 0.03]
        status = np.random.choice(status_opcoes, p=probs_status)
        
        # Frete
        custo_frete = round(random.uniform(5.0, 50.0), 2) if canal['nome'] != 'Loja Física' else 0.0
        
        vendas.append({
            'id_venda': i + 1,
            'data_venda': dt,
            'id_cliente': cliente['id_cliente'],
            'id_produto': produto['id_produto'],
            'id_canal': canal['id_canal'],
            'quantidade': quantidade,
            'valor_venda_total': round(produto['preco_venda'] * quantidade, 2),
            'valor_custo_total': round(produto['preco_custo'] * quantidade, 2),
            'custo_frete': custo_frete,
            'status_pedido': status
        })
    return pd.DataFrame(vendas)

def main():
    # Remover banco antigo se existir
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
        
    df_tempo = gerar_dim_tempo(DATA_INICIO, DATA_FIM)
    df_produtos = gerar_dim_produtos()
    df_clientes = gerar_dim_clientes(NUM_CLIENTES)
    df_canais = gerar_dim_canais()
    df_vendas = gerar_fato_vendas(df_tempo, df_produtos, df_clientes, df_canais, NUM_VENDAS)
    
    print("Conectando ao SQLite e salvando tabelas...")
    conn = sqlite3.connect(DB_NAME)
    
    # Salvar sem o index do pandas, exceto onde apropriado
    df_tempo.drop(columns=['multiplicador_sazonal']).to_sql('dim_tempo', conn, if_exists='replace', index=False)
    df_produtos.to_sql('dim_produtos', conn, if_exists='replace', index=False)
    df_clientes.to_sql('dim_clientes', conn, if_exists='replace', index=False)
    df_canais.to_sql('dim_canais', conn, if_exists='replace', index=False)
    df_vendas.to_sql('fato_vendas', conn, if_exists='replace', index=False)
    
    # Criar índices para otimizar queries
    print("Criando índices de banco de dados...")
    cursor = conn.cursor()
    cursor.execute("CREATE INDEX idx_data_venda ON fato_vendas(data_venda)")
    cursor.execute("CREATE INDEX idx_id_cliente ON fato_vendas(id_cliente)")
    cursor.execute("CREATE INDEX idx_id_produto ON fato_vendas(id_produto)")
    conn.commit()
    conn.close()
    
    print(f"Banco de dados '{DB_NAME}' gerado com sucesso!")

if __name__ == '__main__':
    main()
