"""Extração de dados dos CSVs para tabelas RAW."""

import pandas as pd
import sys
from pathlib import Path
import banco
import config


def ler_csv_em_chunks(arquivo_csv, chunk_size=config.CHUNK_SIZE):
    """Lê um CSV em chunks e retorna um iterador de DataFrames."""
    try:
        chunks = pd.read_csv(
            arquivo_csv,
            sep=config.CSV_SEPARATOR,
            encoding='iso-8859-1',
            chunksize=chunk_size,
            dtype=str,
            low_memory=False,
            on_bad_lines='skip'
        )
        return chunks
    except FileNotFoundError:
        print(f"Erro: Arquivo {arquivo_csv} não encontrado.")
        sys.exit(1)
    except Exception as e:
        print(f"Erro ao ler arquivo {arquivo_csv}: {e}")
        sys.exit(1)


def normalizar_colunas(dataframe):
    """Normaliza nomes de colunas removendo espaços e caracteres especiais."""
    dataframe.columns = [
        col.strip().lower().replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '')
        for col in dataframe.columns
    ]
    return dataframe


def extrair_viagem():
    """Extrai dados da tabela Viagem."""
    print("\n=== Iniciando extração de VIAGEM ===")
    
    try:
        print("  → Truncando tabela...")
        banco.truncar_tabela('raw_viagem')
        
        total_linhas = 0
        for i, chunk in enumerate(ler_csv_em_chunks(config.CSV_VIAGEM)):
            print(f"  → Processando chunk {i+1}...")
            chunk = normalizar_colunas(chunk)
            
            dados = [
                (
                    row.get('identificador_do_processo_de_viagem', ''),
                    row.get('número_da_proposta_pcdp', ''),
                    row.get('situação', ''),
                    row.get('viagem_urgente', ''),
                    row.get('justificativa_urgência_viagem', ''),
                    row.get('código_do_órgão_superior', ''),
                    row.get('nome_do_órgão_superior', ''),
                    row.get('código_órgão_solicitante', ''),
                    row.get('nome_órgão_solicitante', ''),
                    row.get('cpf_viajante', ''),
                    row.get('nome', ''),
                    row.get('cargo', ''),
                    row.get('função', ''),
                    row.get('descrição_função', ''),
                    row.get('período___data_de_início', ''),
                    row.get('período___data_de_fim', ''),
                    row.get('destinos', ''),
                    row.get('motivo', ''),
                    row.get('valor_diárias', ''),
                    row.get('valor_passagens', ''),
                    row.get('valor_devolução', ''),
                    row.get('valor_outros_gastos', ''),
                )
                for _, row in chunk.iterrows()
            ]
            
            colunas = [
                'identificador_processo', 'numero_proposta', 'situacao', 'viagem_urgente',
                'justificativa_urgencia', 'codigo_orgao_superior', 'nome_orgao_superior',
                'codigo_orgao_solicitante', 'nome_orgao_solicitante', 'cpf_viajante',
                'nome_viajante', 'cargo', 'funcao', 'descricao_funcao', 'data_inicio',
                'data_fim', 'destinos', 'motivo', 'valor_diarias', 'valor_passagens',
                'valor_devolucao', 'valor_outros_gastos'
            ]
            
            banco.inserir_em_lote('raw_viagem', colunas, dados)
            total_linhas += len(dados)
        
        print(f"Total de {total_linhas} linhas inseridas em raw_viagem")
        
    except Exception as e:
        print(f"Erro na extração de VIAGEM: {e}")
        raise


def extrair_trecho():
    """Extrai dados da tabela Trecho."""
    print("\n=== Iniciando extração de TRECHO ===")
    
    try:
        banco.truncar_tabela('raw_trecho')
        
        total_linhas = 0
        for chunk in ler_csv_em_chunks(config.CSV_TRECHO):
            chunk = normalizar_colunas(chunk)
            
            dados = [
                (
                    row.get('identificador_do_processo_de_viagem', '').strip(),
                    row.get('número_da_proposta_pcdp', ''),
                    row.get('sequência_trecho', ''),
                    row.get('origem___data', ''),
                    row.get('origem___país', ''),
                    row.get('origem___uf', ''),
                    row.get('origem___cidade', ''),
                    row.get('destino___data', ''),
                    row.get('destino___país', ''),
                    row.get('destino___uf', ''),
                    row.get('destino___cidade', ''),
                    row.get('meio_de_transporte', ''),
                    row.get('número_diárias', ''),
                    row.get('missao', ''),
                )
                for _, row in chunk.iterrows()
            ]
            
            colunas = [
                'identificador_processo', 'numero_proposta', 'sequencia_trecho',
                'data_origem', 'origem_pais', 'origem_uf', 'origem_cidade',
                'data_destino', 'destino_pais', 'destino_uf', 'destino_cidade',
                'meio_transporte', 'numero_diarias', 'eh_missao'
            ]
            
            banco.inserir_em_lote('raw_trecho', colunas, dados)
            total_linhas += len(dados)
        
        print(f"Total de {total_linhas} linhas inseridas em raw_trecho")
        
    except Exception as e:
        print(f"Erro na extração de TRECHO: {e}")
        raise


def extrair_passagem():
    """Extrai dados da tabela Passagem."""
    print("\n=== Iniciando extração de PASSAGEM ===")
    
    try:
        banco.truncar_tabela('raw_passagem')
        
        total_linhas = 0
        for chunk in ler_csv_em_chunks(config.CSV_PASSAGEM):
            chunk = normalizar_colunas(chunk)
            
            dados = [
                (
                    row.get('identificador_do_processo_de_viagem', ''),
                    row.get('número_da_proposta_pcdp', ''),
                    row.get('meio_de_transporte', ''),
                    row.get('país___origem_ida', ''),
                    row.get('uf___origem_ida', ''),
                    row.get('cidade___origem_ida', ''),
                    row.get('país___destino_ida', ''),
                    row.get('uf___destino_ida', ''),
                    row.get('cidade___destino_ida', ''),
                    row.get('país___origem_volta', ''),
                    row.get('uf___origem_volta', ''),
                    row.get('cidade___origem_volta', ''),
                    row.get('pais___destino_volta', ''),
                    row.get('uf___destino_volta', ''),
                    row.get('cidade___destino_volta', ''),
                    row.get('valor_da_passagem', ''),
                    row.get('taxa_de_serviço', ''),
                    row.get('data_da_emissão_compra', ''),
                    row.get('hora_da_emissão_compra', ''),
                )
                for _, row in chunk.iterrows()
            ]
            
            colunas = [
                'identificador_processo', 'numero_proposta', 'meio_transporte',
                'pais_origem_ida', 'uf_origem_ida', 'cidade_origem_ida',
                'pais_destino_ida', 'uf_destino_ida', 'cidade_destino_ida',
                'pais_origem_volta', 'uf_origem_volta', 'cidade_origem_volta',
                'pais_destino_volta', 'uf_destino_volta', 'cidade_destino_volta',
                'valor_passagem', 'taxa_servico', 'data_emissao', 'hora_emissao'
            ]
            
            banco.inserir_em_lote('raw_passagem', colunas, dados)
            total_linhas += len(dados)
        
        print(f"Total de {total_linhas} linhas inseridas em raw_passagem")
        
    except Exception as e:
        print(f"Erro na extração de PASSAGEM: {e}")
        raise


def extrair_pagamento():
    """Extrai dados da tabela Pagamento."""
    print("\n=== Iniciando extração de PAGAMENTO ===")
    
    try:
        banco.truncar_tabela('raw_pagamento')
        
        total_linhas = 0
        for chunk in ler_csv_em_chunks(config.CSV_PAGAMENTO):
            chunk = normalizar_colunas(chunk)
            
            dados = [
                (
                    row.get('identificador_do_processo_de_viagem', ''),
                    row.get('número_da_proposta_pcdp', ''),
                    row.get('código_do_órgão_superior', ''),
                    row.get('nome_do_órgão_superior', ''),
                    row.get('codigo_do_órgão_pagador', ''),
                    row.get('nome_do_órgao_pagador', ''),
                    row.get('código_da_unidade_gestora_pagadora', ''),
                    row.get('nome_da_unidade_gestora_pagadora', ''),
                    row.get('tipo_de_pagamento', ''),
                    row.get('valor', ''),
                )
                for _, row in chunk.iterrows()
            ]
            
            colunas = [
                'identificador_processo', 'numero_proposta', 'codigo_orgao_superior',
                'nome_orgao_superior', 'codigo_orgao_pagador', 'nome_orgao_pagador',
                'codigo_unidade_gestora', 'nome_unidade_gestora', 'tipo_pagamento', 'valor'
            ]
            
            banco.inserir_em_lote('raw_pagamento', colunas, dados)
            total_linhas += len(dados)
        
        print(f"Total de {total_linhas} linhas inseridas em raw_pagamento")
        
    except Exception as e:
        print(f"Erro na extração de PAGAMENTO: {e}")
        raise


def main():
    """Função principal de extração."""
    print("=" * 60)
    print("ETAPA 1: EXTRAÇÃO (RAW)")
    print("=" * 60)
    
    try:
        extrair_viagem()
        extrair_trecho()
        extrair_passagem()
        extrair_pagamento()
        
        print("\n" + "=" * 60)
        print("✓ EXTRAÇÃO CONCLUÍDA COM SUCESSO")
        print("=" * 60)
        
    except Exception as e:
        print("\n" + "=" * 60)
        print(f"✗ ERRO NA EXTRAÇÃO: {e}")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
