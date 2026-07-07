"""Funções de conexão e operações com banco de dados."""

import psycopg2
from psycopg2 import sql
from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME


def conectar():
    """Estabelece conexão com o banco de dados."""
    try:
        conexao = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        return conexao
    except psycopg2.Error as e:
        print(f"Erro ao conectar ao banco: {e}")
        raise


def executar_query(query, conexao=None):
    """Executa uma query sem retorno (CREATE, DROP, TRUNCATE, etc.)."""
    fechar_conexao = False
    
    if conexao is None:
        conexao = conectar()
        fechar_conexao = True
    
    try:
        cursor = conexao.cursor()
        cursor.execute(query)
        conexao.commit()
        cursor.close()
        print(f"Query executada com sucesso.")
    except psycopg2.Error as e:
        conexao.rollback()
        print(f"Erro ao executar query: {e}")
        raise
    finally:
        if fechar_conexao:
            conexao.close()


def truncar_tabela(nome_tabela, conexao=None):
    """Realiza TRUNCATE em uma tabela."""
    fechar_conexao = False
    
    if conexao is None:
        conexao = conectar()
        fechar_conexao = True
    
    try:
        cursor = conexao.cursor()
        query = sql.SQL("TRUNCATE TABLE {} CASCADE").format(
            sql.Identifier(nome_tabela)
        )
        cursor.execute(query)
        conexao.commit()
        cursor.close()
        print(f"Tabela {nome_tabela} truncada com sucesso.")
    except psycopg2.Error as e:
        conexao.rollback()
        print(f"Erro ao truncar tabela {nome_tabela}: {e}")
        raise
    finally:
        if fechar_conexao:
            conexao.close()


def inserir_em_lote(nome_tabela, colunas, dados, conexao=None):
    """Insere dados em lote na tabela especificada."""
    fechar_conexao = False
    
    if conexao is None:
        conexao = conectar()
        fechar_conexao = True
    
    if not dados:
        print(f"Nenhum dado para inserir em {nome_tabela}")
        return
    
    try:
        cursor = conexao.cursor()
        
        # Construir a query de INSERT
        colunas_sql = sql.SQL(", ").join([sql.Identifier(col) for col in colunas])
        placeholders = sql.SQL(", ").join([sql.Placeholder()] * len(colunas))
        query = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
            sql.Identifier(nome_tabela),
            colunas_sql,
            placeholders
        )
        
        # Executar insert em lote
        cursor.executemany(query, dados)
        conexao.commit()
        
        linhas_inseridas = cursor.rowcount
        cursor.close()
        
        print(f"{linhas_inseridas} linhas inseridas em {nome_tabela}")
        
    except psycopg2.Error as e:
        conexao.rollback()
        print(f"Erro ao inserir dados em {nome_tabela}: {e}")
        raise
    finally:
        if fechar_conexao:
            conexao.close()


def ler_dados(query, conexao=None):
    """Executa uma query e retorna os resultados."""
    fechar_conexao = False
    
    if conexao is None:
        conexao = conectar()
        fechar_conexao = True
    
    try:
        cursor = conexao.cursor()
        cursor.execute(query)
        resultados = cursor.fetchall()
        cursor.close()
        return resultados
    except psycopg2.Error as e:
        print(f"Erro ao ler dados: {e}")
        raise
    finally:
        if fechar_conexao:
            conexao.close()


def contar_registros(nome_tabela, conexao=None):
    """Conta o número de registros em uma tabela."""
    fechar_conexao = False
    
    if conexao is None:
        conexao = conectar()
        fechar_conexao = True
    
    try:
        cursor = conexao.cursor()
        query = sql.SQL("SELECT COUNT(*) FROM {}").format(
            sql.Identifier(nome_tabela)
        )
        cursor.execute(query)
        resultado = cursor.fetchone()
        cursor.close()
        return resultado[0] if resultado else 0
    except psycopg2.Error as e:
        print(f"Erro ao contar registros em {nome_tabela}: {e}")
        raise
    finally:
        if fechar_conexao:
            conexao.close()
