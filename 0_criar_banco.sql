-- Criação das tabelas RAW (Staging)
-- Todas as colunas em VARCHAR, sem constraints

DROP TABLE IF EXISTS raw_pagamento CASCADE;
DROP TABLE IF EXISTS raw_passagem CASCADE;
DROP TABLE IF EXISTS raw_trecho CASCADE;
DROP TABLE IF EXISTS raw_viagem CASCADE;

CREATE TABLE raw_viagem (
    identificador_processo VARCHAR,
    numero_proposta VARCHAR,
    situacao VARCHAR,
    viagem_urgente VARCHAR,
    justificativa_urgencia VARCHAR,
    codigo_orgao_superior VARCHAR,
    nome_orgao_superior VARCHAR,
    codigo_orgao_solicitante VARCHAR,
    nome_orgao_solicitante VARCHAR,
    cpf_viajante VARCHAR,
    nome_viajante VARCHAR,
    cargo VARCHAR,
    funcao VARCHAR,
    descricao_funcao VARCHAR,
    data_inicio VARCHAR,
    data_fim VARCHAR,
    destinos VARCHAR,
    motivo VARCHAR,
    valor_diarias VARCHAR,
    valor_passagens VARCHAR,
    valor_devolucao VARCHAR,
    valor_outros_gastos VARCHAR
);

CREATE TABLE raw_passagem (
    identificador_processo VARCHAR,
    numero_proposta VARCHAR,
    meio_transporte VARCHAR,
    pais_origem_ida VARCHAR,
    uf_origem_ida VARCHAR,
    cidade_origem_ida VARCHAR,
    pais_destino_ida VARCHAR,
    uf_destino_ida VARCHAR,
    cidade_destino_ida VARCHAR,
    pais_origem_volta VARCHAR,
    uf_origem_volta VARCHAR,
    cidade_origem_volta VARCHAR,
    pais_destino_volta VARCHAR,
    uf_destino_volta VARCHAR,
    cidade_destino_volta VARCHAR,
    valor_passagem VARCHAR,
    taxa_servico VARCHAR,
    data_emissao VARCHAR,
    hora_emissao VARCHAR
);

CREATE TABLE raw_pagamento (
    identificador_processo VARCHAR,
    numero_proposta VARCHAR,
    codigo_orgao_superior VARCHAR,
    nome_orgao_superior VARCHAR,
    codigo_orgao_pagador VARCHAR,
    nome_orgao_pagador VARCHAR,
    codigo_unidade_gestora VARCHAR,
    nome_unidade_gestora VARCHAR,
    tipo_pagamento VARCHAR,
    valor VARCHAR
);

CREATE TABLE raw_trecho (
    identificador_processo VARCHAR,
    numero_proposta VARCHAR,
    sequencia_trecho VARCHAR,
    data_origem VARCHAR,
    origem_pais VARCHAR,
    origem_uf VARCHAR,
    origem_cidade VARCHAR,
    data_destino VARCHAR,
    destino_pais VARCHAR,
    destino_uf VARCHAR,
    destino_cidade VARCHAR,
    meio_transporte VARCHAR,
    numero_diarias VARCHAR,
    eh_missao VARCHAR
);

-- Criação das tabelas SILVER (Data Warehouse)
-- Com tipos de dados apropriados, PKs, FKs e constraints

DROP TABLE IF EXISTS silver_pagamento CASCADE;
DROP TABLE IF EXISTS silver_passagem CASCADE;
DROP TABLE IF EXISTS silver_trecho CASCADE;
DROP TABLE IF EXISTS silver_viagem CASCADE;

CREATE TABLE silver_viagem (
    id_viagem SERIAL PRIMARY KEY,
    identificador_processo VARCHAR(20) NOT NULL UNIQUE,
    numero_proposta VARCHAR(20) NOT NULL,
    data_inicio DATE NOT NULL,
    data_fim DATE NOT NULL,
    codigo_orgao_solicitante VARCHAR(10) NOT NULL,
    nome_orgao_solicitante VARCHAR(255) NOT NULL,
    cpf_viajante VARCHAR(50) NOT NULL,
    nome_viajante VARCHAR(255) NOT NULL,
    cargo VARCHAR(255),
    funcao VARCHAR(255),
    destino VARCHAR(1000) NOT NULL,
    motivo TEXT,
    valor_diarias DECIMAL(12, 2),
    valor_passagens DECIMAL(12, 2),
    valor_devolucao DECIMAL(12, 2),
    valor_outros_gastos DECIMAL(12, 2),
    valor_total DECIMAL(12, 2) CHECK (valor_total >= 0),
    duracao_dias INTEGER CHECK (duracao_dias >= 0),
    data_insercao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE silver_trecho (
    id_trecho SERIAL PRIMARY KEY,
    id_viagem INTEGER NOT NULL,
    numero_proposta VARCHAR(20) NOT NULL,
    sequencia_trecho INTEGER NOT NULL,
    data_origem DATE NOT NULL,
    origem_pais VARCHAR(50) NOT NULL,
    origem_uf VARCHAR(50) NOT NULL,
    origem_cidade VARCHAR(100) NOT NULL,
    data_destino DATE NOT NULL,
    destino_pais VARCHAR(50) NOT NULL,
    destino_uf VARCHAR(50) NOT NULL,
    destino_cidade VARCHAR(100) NOT NULL,
    meio_transporte VARCHAR(50) NOT NULL,
    numero_diarias DECIMAL(5, 2),
    eh_missao BOOLEAN,
    data_insercao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_viagem) REFERENCES silver_viagem(id_viagem) ON DELETE CASCADE,
    UNIQUE(id_viagem, sequencia_trecho)
);

CREATE TABLE silver_passagem (
    id_passagem SERIAL PRIMARY KEY,
    id_viagem INTEGER NOT NULL,
    numero_proposta VARCHAR(20) NOT NULL,
    meio_transporte VARCHAR(50) NOT NULL,
    pais_origem_ida VARCHAR(100),
    uf_origem_ida VARCHAR(50),
    cidade_origem_ida VARCHAR(100),
    pais_destino_ida VARCHAR(100),
    uf_destino_ida VARCHAR(50),
    cidade_destino_ida VARCHAR(100),
    pais_origem_volta VARCHAR(100),
    uf_origem_volta VARCHAR(50),
    cidade_origem_volta VARCHAR(100),
    pais_destino_volta VARCHAR(100),
    uf_destino_volta VARCHAR(50),
    cidade_destino_volta VARCHAR(100),
    valor_passagem DECIMAL(12, 2) NOT NULL CHECK (valor_passagem >= 0),
    taxa_servico DECIMAL(12, 2) DEFAULT 0 CHECK (taxa_servico >= 0),
    data_emissao DATE,
    hora_emissao VARCHAR(10),
    data_insercao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_viagem) REFERENCES silver_viagem(id_viagem) ON DELETE CASCADE
);

CREATE TABLE silver_pagamento (
    id_pagamento SERIAL PRIMARY KEY,
    id_viagem INTEGER NOT NULL,
    numero_proposta VARCHAR(20) NOT NULL,
    codigo_orgao_superior VARCHAR(10) NOT NULL,
    nome_orgao_superior VARCHAR(255) NOT NULL,
    codigo_orgao_pagador VARCHAR(10) NOT NULL,
    nome_orgao_pagador VARCHAR(255) NOT NULL,
    codigo_unidade_gestora VARCHAR(10) NOT NULL,
    nome_unidade_gestora VARCHAR(255) NOT NULL,
    tipo_pagamento VARCHAR(50) NOT NULL,
    valor DECIMAL(12, 2) NOT NULL CHECK (valor >= 0),
    data_insercao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_viagem) REFERENCES silver_viagem(id_viagem) ON DELETE CASCADE
);

-- Índices para otimização
CREATE INDEX idx_silver_trecho_id_viagem ON silver_trecho(id_viagem);
CREATE INDEX idx_silver_passagem_id_viagem ON silver_passagem(id_viagem);
CREATE INDEX idx_silver_pagamento_id_viagem ON silver_pagamento(id_viagem);
CREATE INDEX idx_silver_viagem_data_inicio ON silver_viagem(data_inicio);
CREATE INDEX idx_silver_viagem_codigo_orgao ON silver_viagem(codigo_orgao_solicitante);
