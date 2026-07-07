"""Configurações do projeto ETL."""

import os
from dotenv import load_dotenv

load_dotenv()

# Banco de dados
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_USER = os.getenv('DB_USER', 'SEU_USUARIO')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'SUA_SENHA')
DB_NAME = os.getenv('DB_NAME', 'etl_database')

# Arquivos CSV
CSV_VIAGEM = '2025_Viagem.csv'
CSV_PASSAGEM = '2025_Passagem.csv'
CSV_PAGAMENTO = '2025_Pagamento.csv'
CSV_TRECHO = '2025_Trecho.csv'

# Configurações de leitura
CSV_ENCODING = 'latin-1'
CSV_SEPARATOR = ';'
CHUNK_SIZE = 1000

# Tabelas
RAW_TABLES = [
    'raw_viagem',
    'raw_pagamento',
    'raw_passagem',
    'raw_trecho'
]

SILVER_TABLES = [
    'silver_viagem',
    'silver_pagamento',
    'silver_passagem',
    'silver_trecho'
]

GOLD_TABLES = [
    'gold_analise'
]
