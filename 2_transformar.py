"""Transformação de dados de RAW para SILVER."""

import sys
from datetime import datetime
import banco


def converter_data(data_str):
    """Converte data do formato DD/MM/AAAA para DATE."""
    if not data_str or data_str.strip() == '':
        return None
    try:
        return datetime.strptime(data_str.strip(), '%d/%m/%Y').date()
    except (ValueError, AttributeError):
        return None


def converter_decimal(valor_str):
    """Converte valor com vírgula para decimal (1272,97 -> 1272.97)."""
    if not valor_str or valor_str.strip() == '':
        return 0.00
    try:
        valor_limpo = valor_str.strip().replace('.', '').replace(',', '.')
        return float(valor_limpo)
    except (ValueError, AttributeError):
        return 0.00


def converter_booleano(valor_str):
    """Converte string para booleano."""
    if not valor_str:
        return None
    valor_lower = valor_str.strip().lower()
    if valor_lower in ['sim', 'yes', 's', '1', 'true']:
        return True
    elif valor_lower in ['não', 'no', 'n', '0', 'false']:
        return False
    return None


def calcular_duracao_dias(data_inicio, data_fim):
    """Calcula a duração em dias entre duas datas."""
    if data_inicio is None or data_fim is None:
        return 0
    try:
        delta = data_fim - data_inicio
        return delta.days
    except:
        return 0


def transformar_viagem():
    """Transforma dados da tabela VIAGEM de RAW para SILVER."""
    print("\n=== Transformando VIAGEM ===")
    
    try:
        conexao = banco.conectar()
        cursor = conexao.cursor()
        
        # Ler dados de raw_viagem
        query_raw = "SELECT * FROM raw_viagem ORDER BY identificador_processo"
        cursor.execute(query_raw)
        registros = cursor.fetchall()
        
        print(f"Lendo {len(registros)} registros de raw_viagem")
        
        # Transformar dados
        dados_silver = []
        for row in registros:
            (identificador_processo, numero_proposta, situacao, viagem_urgente,
             justificativa_urgencia, codigo_orgao_superior, nome_orgao_superior,
             codigo_orgao_solicitante, nome_orgao_solicitante, cpf_viajante,
             nome_viajante, cargo, funcao, descricao_funcao, data_inicio_str,
             data_fim_str, destinos, motivo, valor_diarias_str, valor_passagens_str,
             valor_devolucao_str, valor_outros_gastos_str) = row
            
            # Conversões
            data_inicio = converter_data(data_inicio_str)
            data_fim = converter_data(data_fim_str)
            valor_diarias = converter_decimal(valor_diarias_str)
            valor_passagens = converter_decimal(valor_passagens_str)
            valor_devolucao = converter_decimal(valor_devolucao_str)
            valor_outros_gastos = converter_decimal(valor_outros_gastos_str)
            
            # Cálculos
            valor_total = valor_diarias + valor_passagens + valor_devolucao + valor_outros_gastos
            duracao_dias = calcular_duracao_dias(data_inicio, data_fim)
            
            dados_silver.append((
                identificador_processo,
                numero_proposta,
                data_inicio,
                data_fim,
                codigo_orgao_solicitante,
                nome_orgao_solicitante,
                cpf_viajante,
                nome_viajante,
                cargo,
                funcao,
                destinos,
                motivo,
                valor_diarias,
                valor_passagens,
                valor_devolucao,
                valor_outros_gastos,
                valor_total,
                duracao_dias
            ))
        
        # Truncar silver_viagem
        banco.truncar_tabela('silver_viagem', conexao)
        
        # Inserir em silver_viagem
        colunas_silver = [
            'identificador_processo', 'numero_proposta', 'data_inicio', 'data_fim',
            'codigo_orgao_solicitante', 'nome_orgao_solicitante', 'cpf_viajante',
            'nome_viajante', 'cargo', 'funcao', 'destino', 'motivo',
            'valor_diarias', 'valor_passagens', 'valor_devolucao', 'valor_outros_gastos',
            'valor_total', 'duracao_dias'
        ]
        
        banco.inserir_em_lote('silver_viagem', colunas_silver, dados_silver, conexao)
        
        cursor.close()
        conexao.close()
        
    except Exception as e:
        print(f"Erro na transformação de VIAGEM: {e}")
        raise


def transformar_trecho():
    """Transforma dados da tabela TRECHO de RAW para SILVER."""
    print("\n=== Transformando TRECHO ===")
    
    try:
        conexao = banco.conectar()
        cursor = conexao.cursor()
        
        # Ler dados de raw_trecho
        query_raw = "SELECT * FROM raw_trecho ORDER BY identificador_processo, sequencia_trecho"
        cursor.execute(query_raw)
        registros = cursor.fetchall()
        
        print(f"Lendo {len(registros)} registros de raw_trecho")
        
        # Para mapear o id_viagem
        query_viagem_map = "SELECT id_viagem, identificador_processo FROM silver_viagem"
        cursor.execute(query_viagem_map)
        mapa_viagem = {row[1]: row[0] for row in cursor.fetchall()}
        
        # Transformar dados
        dados_silver = []
        for row in registros:
            (identificador_processo, numero_proposta, sequencia_trecho,
             data_origem_str, origem_pais, origem_uf, origem_cidade,
             data_destino_str, destino_pais, destino_uf, destino_cidade,
             meio_transporte, numero_diarias_str, eh_missao_str) = row
            
            # Buscar id_viagem
            id_viagem = mapa_viagem.get(identificador_processo)
            if id_viagem is None:
                print(f"Aviso: id_viagem não encontrado para {identificador_processo}")
                continue
            
            # Conversões
            data_origem = converter_data(data_origem_str)
            data_destino = converter_data(data_destino_str)
            sequencia = int(sequencia_trecho) if sequencia_trecho else 0
            numero_diarias = converter_decimal(numero_diarias_str)
            eh_missao = converter_booleano(eh_missao_str)
            
            dados_silver.append((
                id_viagem,
                numero_proposta,
                sequencia,
                data_origem,
                origem_pais,
                origem_uf,
                origem_cidade,
                data_destino,
                destino_pais,
                destino_uf,
                destino_cidade,
                meio_transporte,
                numero_diarias,
                eh_missao
            ))
        
        # Truncar silver_trecho
        banco.truncar_tabela('silver_trecho', conexao)
        
        # Inserir em silver_trecho
        colunas_silver = [
            'id_viagem', 'numero_proposta', 'sequencia_trecho',
            'data_origem', 'origem_pais', 'origem_uf', 'origem_cidade',
            'data_destino', 'destino_pais', 'destino_uf', 'destino_cidade',
            'meio_transporte', 'numero_diarias', 'eh_missao'
        ]
        
        banco.inserir_em_lote('silver_trecho', colunas_silver, dados_silver, conexao)
        
        cursor.close()
        conexao.close()
        
    except Exception as e:
        print(f"Erro na transformação de TRECHO: {e}")
        raise


def transformar_passagem():
    """Transforma dados da tabela PASSAGEM de RAW para SILVER."""
    print("\n=== Transformando PASSAGEM ===")
    
    try:
        conexao = banco.conectar()
        cursor = conexao.cursor()
        
        # Ler dados de raw_passagem
        query_raw = "SELECT * FROM raw_passagem ORDER BY identificador_processo"
        cursor.execute(query_raw)
        registros = cursor.fetchall()
        
        print(f"Lendo {len(registros)} registros de raw_passagem")
        
        # Para mapear o id_viagem
        query_viagem_map = "SELECT id_viagem, identificador_processo FROM silver_viagem"
        cursor.execute(query_viagem_map)
        mapa_viagem = {row[1]: row[0] for row in cursor.fetchall()}
        
        # Transformar dados
        dados_silver = []
        for row in registros:
            (identificador_processo, numero_proposta, meio_transporte,
             pais_origem_ida, uf_origem_ida, cidade_origem_ida,
             pais_destino_ida, uf_destino_ida, cidade_destino_ida,
             pais_origem_volta, uf_origem_volta, cidade_origem_volta,
             pais_destino_volta, uf_destino_volta, cidade_destino_volta,
             valor_passagem_str, taxa_servico_str, data_emissao_str, hora_emissao) = row
            
            # Buscar id_viagem
            id_viagem = mapa_viagem.get(identificador_processo)
            if id_viagem is None:
                print(f"Aviso: id_viagem não encontrado para {identificador_processo}")
                continue
            
            # Conversões
            valor_passagem = converter_decimal(valor_passagem_str)
            taxa_servico = converter_decimal(taxa_servico_str)
            data_emissao = converter_data(data_emissao_str)
            
            dados_silver.append((
                id_viagem,
                numero_proposta,
                meio_transporte,
                pais_origem_ida,
                uf_origem_ida,
                cidade_origem_ida,
                pais_destino_ida,
                uf_destino_ida,
                cidade_destino_ida,
                pais_origem_volta,
                uf_origem_volta,
                cidade_origem_volta,
                pais_destino_volta,
                uf_destino_volta,
                cidade_destino_volta,
                valor_passagem,
                taxa_servico,
                data_emissao,
                hora_emissao
            ))
        
        # Truncar silver_passagem
        banco.truncar_tabela('silver_passagem', conexao)
        
        # Inserir em silver_passagem
        colunas_silver = [
            'id_viagem', 'numero_proposta', 'meio_transporte',
            'pais_origem_ida', 'uf_origem_ida', 'cidade_origem_ida',
            'pais_destino_ida', 'uf_destino_ida', 'cidade_destino_ida',
            'pais_origem_volta', 'uf_origem_volta', 'cidade_origem_volta',
            'pais_destino_volta', 'uf_destino_volta', 'cidade_destino_volta',
            'valor_passagem', 'taxa_servico', 'data_emissao', 'hora_emissao'
        ]
        
        banco.inserir_em_lote('silver_passagem', colunas_silver, dados_silver, conexao)
        
        cursor.close()
        conexao.close()
        
    except Exception as e:
        print(f"Erro na transformação de PASSAGEM: {e}")
        raise


def transformar_pagamento():
    """Transforma dados da tabela PAGAMENTO de RAW para SILVER."""
    print("\n=== Transformando PAGAMENTO ===")
    
    try:
        conexao = banco.conectar()
        cursor = conexao.cursor()
        
        # Ler dados de raw_pagamento
        query_raw = "SELECT * FROM raw_pagamento ORDER BY identificador_processo"
        cursor.execute(query_raw)
        registros = cursor.fetchall()
        
        print(f"Lendo {len(registros)} registros de raw_pagamento")
        
        # Para mapear o id_viagem
        query_viagem_map = "SELECT id_viagem, identificador_processo FROM silver_viagem"
        cursor.execute(query_viagem_map)
        mapa_viagem = {row[1]: row[0] for row in cursor.fetchall()}
        
        # Transformar dados
        dados_silver = []
        for row in registros:
            (identificador_processo, numero_proposta, codigo_orgao_superior,
             nome_orgao_superior, codigo_orgao_pagador, nome_orgao_pagador,
             codigo_unidade_gestora, nome_unidade_gestora, tipo_pagamento, valor_str) = row
            
            # Buscar id_viagem
            id_viagem = mapa_viagem.get(identificador_processo)
            if id_viagem is None:
                print(f"Aviso: id_viagem não encontrado para {identificador_processo}")
                continue
            
            # Conversões
            valor = converter_decimal(valor_str)
            
            dados_silver.append((
                id_viagem,
                numero_proposta,
                codigo_orgao_superior,
                nome_orgao_superior,
                codigo_orgao_pagador,
                nome_orgao_pagador,
                codigo_unidade_gestora,
                nome_unidade_gestora,
                tipo_pagamento,
                valor
            ))
        
        # Truncar silver_pagamento
        banco.truncar_tabela('silver_pagamento', conexao)
        
        # Inserir em silver_pagamento
        colunas_silver = [
            'id_viagem', 'numero_proposta', 'codigo_orgao_superior',
            'nome_orgao_superior', 'codigo_orgao_pagador', 'nome_orgao_pagador',
            'codigo_unidade_gestora', 'nome_unidade_gestora', 'tipo_pagamento', 'valor'
        ]
        
        banco.inserir_em_lote('silver_pagamento', colunas_silver, dados_silver, conexao)
        
        cursor.close()
        conexao.close()
        
    except Exception as e:
        print(f"Erro na transformação de PAGAMENTO: {e}")
        raise


def main():
    """Função principal de transformação."""
    print("=" * 60)
    print("ETAPA 2: TRANSFORMAÇÃO (RAW → SILVER)")
    print("=" * 60)
    
    try:
        transformar_viagem()
        transformar_trecho()
        transformar_passagem()
        transformar_pagamento()
        
        print("\n" + "=" * 60)
        print("✓ TRANSFORMAÇÃO CONCLUÍDA COM SUCESSO")
        print("=" * 60)
        
    except Exception as e:
        print("\n" + "=" * 60)
        print(f"✗ ERRO NA TRANSFORMAÇÃO: {e}")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
