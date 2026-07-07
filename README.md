# Pipeline ETL - Arquitetura Medallion

## 📋 Descrição do Projeto

Este projeto implementa um **pipeline ETL completo** em Python utilizando PostgreSQL, seguindo a **Arquitetura Medallion (Raw → Silver → Gold)** para análise de dados de viagens e despesas públicas.

O pipeline é **idempotente** e funciona do zero, bastando executar os arquivos em ordem sequencial.

**📥 [DOWNLOAD BASE DE DADOS BRUTA](https://drive.google.com/drive/folders/1PiesrIfxaNEkcct5JFmVngPeKELgursD)** (Arquivos .csv).

---

## 🏗️ Arquitetura Medallion

### 1️⃣ **Camada RAW (Staging)**
- Importação bruta dos dados dos CSVs
- Todas as colunas em `VARCHAR`
- Sem constraints (PK, FK, NOT NULL)
- Tabelas: `raw_viagem`, `raw_pagamento`, `raw_passagem`, `raw_trecho`

### 2️⃣ **Camada SILVER (Data Warehouse)**
- Dados transformados e normalizados
- Tipos de dados apropriados (DATE, DECIMAL, INTEGER, BOOLEAN)
- Constraints: Primary Keys, Foreign Keys, NOT NULL, CHECK, UNIQUE
- Cálculos derivados: `valor_total`, `duracao_dias`
- Tabelas: `silver_viagem`, `silver_pagamento`, `silver_passagem`, `silver_trecho`

### 3️⃣ **Camada GOLD (Analytics)**
- Tabela `gold_analise`: Fatos e dimensões agregadas
- View `view_gold_resumo_orgao`: Análise estratégica por órgão
- Cálculos consolidados para BI e relatórios

---

## 🛠️ Tecnologias

- **Python 3.8+**
- **PostgreSQL 12+**
- **psycopg2** - Driver PostgreSQL
- **pandas** - Manipulação de dados
- **matplotlib** - Visualizações
- **python-dotenv** - Gerenciamento de variáveis de ambiente
- **Jupyter Notebook** - Análise interativa

---

## 📦 Instalação e Configuração

### 1. Clonar/Preparar Ambiente

```bash
cd projeto_avaliativo
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

### 2. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 3. Configurar Variáveis de Ambiente

Copiar `.env.example` para `.env` e preencher com suas credenciais PostgreSQL:

```bash
DB_HOST=localhost
DB_PORT=5432
DB_USER=seu_usuario
DB_PASSWORD=sua_senha
DB_NAME=etl_database
```

### 4. Criar Banco de Dados

```bash
# No PostgreSQL
CREATE DATABASE etl_database;
```

---

## ▶️ Como Executar

### Passo 1: Criar Estrutura de Tabelas

```bash
psql -U seu_usuario -d etl_database -f 0_criar_banco.sql
```

ou via Python:

```python
import banco
banco.executar_query(open('0_criar_banco.sql').read())
```

### Passo 2: Extrair Dados (RAW)

```bash
python 1_extrair.py
```

**O que faz:**
- Lê os 4 CSVs (com encoding `latin-1` e separador `;`)
- Realiza TRUNCATE nas tabelas RAW
- Insere dados em lotes

### Passo 3: Transformar Dados (RAW → SILVER)

```bash
python 2_transformar.py
```

**O que faz:**
- Converte datas `DD/MM/AAAA` → `DATE`
- Converte valores `1272,97` → `1272.97`
- Calcula `valor_total` = soma de todas as parcelas
- Calcula `duracao_dias` = diferença entre data fim e data início
- Cria relacionamentos via Foreign Keys

### Passo 4: Análise e Camada GOLD

```bash
jupyter notebook 3_analise.ipynb
```

**O que inclui:**
- 7 perguntas de negócio respondidas
- Consultas SQL otimizadas com JOINs e GROUP BY
- Tabelas descritivas em pandas
- Gráficos com matplotlib (título, eixos, legenda)
- Tabela GOLD com métricas agregadas
- View GOLD para análise estratégica

---

## 📊 Perguntas de Negócio Respondidas

1. ✅ Os 5 órgãos com maior custo total?
2. ✅ Os 3 destinos com maior custo médio por viagem?
3. ✅ A viagem de maior duração e seu custo total?
4. ✅ Qual o tipo de pagamento com maior valor médio?
5. ✅ Qual o meio de transporte mais usado nos trechos?
6. ✅ Qual UF de destino aparece em mais trechos?
7. ✅ Qual órgão pagou mais no total?

---

## 📁 Estrutura do Projeto

```
projeto_avaliativo/
├── config.py                 # Configurações centralizadas
├── banco.py                  # Funções de conexão e operações BD
├── 0_criar_banco.sql        # SQL: criar tabelas RAW e SILVER
├── 1_extrair.py             # Etapa 1: Extração (RAW)
├── 2_transformar.py         # Etapa 2: Transformação (RAW → SILVER)
├── 3_analise.ipynb          # Etapa 3: Análise (GOLD)
├── .env.example             # Template de variáveis de ambiente
├── .gitignore               # Arquivos a ignorar no Git
├── requirements.txt         # Dependências Python
└── README.md                # Este arquivo
```

---

## ✅ Resultado Esperado

### Após executar `0_criar_banco.sql`
- 4 tabelas RAW criadas (vazias)
- 4 tabelas SILVER criadas (vazias)

### Após executar `1_extrair.py`
```
=== Iniciando extração de VIAGEM ===
Total de XXX linhas inseridas em raw_viagem

=== Iniciando extração de TRECHO ===
Total de XXX linhas inseridas em raw_trecho

=== Iniciando extração de PASSAGEM ===
Total de XXX linhas inseridas em raw_passagem

=== Iniciando extração de PAGAMENTO ===
Total de XXX linhas inseridas em raw_pagamento
```

### Após executar `2_transformar.py`
```
=== Transformando VIAGEM ===
XXX linhas inseridas em silver_viagem

=== Transformando TRECHO ===
XXX linhas inseridas em silver_trecho

=== Transformando PASSAGEM ===
XXX linhas inseridas em silver_passagem

=== Transformando PAGAMENTO ===
XXX linhas inseridas em silver_pagamento
```

### Após executar `3_analise.ipynb`
- ✓ 7 tabelas com análises
- ✓ 7 gráficos informativos
- ✓ Tabela GOLD criada
- ✓ VIEW GOLD criada

---

## 🎯 Características Principais

### ✅ Qualidade de Código
- PEP-8 compliant
- Funções reutilizáveis
- Sem duplicação
- Separação de responsabilidades
- Tratamento de exceções robusto

### ✅ Idempotência
- Todas as tabelas são truncadas antes da carga
- Código pode ser executado múltiplas vezes com segurança

### ✅ Performance
- Leitura de CSVs em chunks (blocos)
- Inserção em lote via `executemany()`
- Índices em colunas críticas (Foreign Keys, datas)

### ✅ Modularização
- `config.py` - Centralize todas as constantes
- `banco.py` - Funções de banco reutilizáveis
- Scripts separados por etapa (RAW, SILVER, GOLD)

---

## 🔄 Transformações Implementadas

| Campo | Transformação | Exemplo |
|-------|---------------|---------| 
| Data | `DD/MM/AAAA` → `DATE` | `01/03/2025` → `2025-03-01` |
| Decimal | `1272,97` → `1272.97` | Padrão SQL |
| valor_total | Soma de parcelas | `diárias + passagens + devolução + outros` |
| duracao_dias | `data_fim - data_inicio` | Cálculo automático |
| Booleano | Conversão de string | `"Sim"/"Não"` → `True/False` |

---

## 🚀 Melhorias Futuras

- [ ] Integração com Apache Airflow para orquestração
- [ ] Testes unitários com pytest
- [ ] Dashboard interativo com Plotly/Dash
- [ ] Particionamento de tabelas por data
- [ ] Encriptação de dados sensíveis
- [ ] Auditoria de cargas (logs de execução)
- [ ] Validações de qualidade de dados (dbt)
- [ ] Replicação em múltiplos ambientes (dev, staging, prod)

---

## 📝 Notas Importantes

1. **Backup**: Sempre faça backup do banco antes de executar o pipeline em produção
2. **Dados Sensíveis**: CPF está mascarado nos CSVs originais
3. **Encoding**: CSVs utilizam `latin-1` com separador `;`
4. **Dependências**: PostgreSQL 12+ recomendado
5. **Python**: Testado com Python 3.8+

---


