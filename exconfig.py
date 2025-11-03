# config.py

import os

# --- Diretórios ---
RAW_DATA_PATH = os.path.join('data', 'raw')
PROCESSED_DATA_PATH = os.path.join('data', 'processed')

# --- CNAES ALVO (Exemplos: Usar apenas o CNAE Principal para precisão) ---
CNAES_ALVO = [
    '4744099', '4744005', '9999999', '4120400', 
    '4399103', '2330302', '4679699'
]

# --- Configurações de Leitura de CSVs (Validada) ---
ENCODING = 'latin1'
DELIMITER = ';'
DECIMAL = ',' 
CHUNK_SIZE = 500000 

# --- Estrutura do Arquivo EMPRESAS ---
EMPRESAS_DTYPES = {
    0: 'str', 1: 'str', 2: 'str', 3: 'str', 4: 'float64', 5: 'str', 6: 'str'
}
EMPRESAS_COLNAMES = ['CNPJ_BASICO', 'RAZAO_SOCIAL', 'NATUREZA_JURIDICA',
                     'QUALIFICACAO_RESPONSAVEL', 'CAPITAL_SOCIAL', 'PORTE',
                     'ENTE_FEDERATIVO']

# --- Estrutura do Arquivo ESTABELECIMENTOS (Mapeamento Final) ---
ESTAB_DTYPES = {
    0: 'str', 1: 'str', 2: 'str', 3: 'str', 4: 'str', 5: 'str', 6: 'str', 7: 'str', 
    11: 'str',  # CNAE PRINCIPAL
    12: 'str',  # CNAES SECUNDÁRIOS
    13: 'str',  # TIPO DE LOGRADOURO
    14: 'str',  # LOGRADOURO (Nome da Rua)
    15: 'str',  # NUMERO
    16: 'str',  # COMPLEMENTO
    17: 'str',  # BAIRRO
    18: 'str',  # CEP
    19: 'str',  # UF
    20: 'str',  # COD_MUNICIPIO (Código de 4 dígitos)
    21: 'str',  # DDD
    22: 'str',  # NÚMERO DO TELEFONE
    23: 'str',  # FAX
    24: 'str',  # FAX COMPLEMENTAR
    25: 'str',  # COLUNA VAZIA DE COMPENSAÇÃO (Alinhamento)
    26: 'str'   # EMAIL (Índice final)
}
ESTAB_COL_INDICES = list(ESTAB_DTYPES.keys())

ESTAB_COLNAMES = [
    'CNPJ_BASICO', 'CNPJ_ORDEM', 'CNPJ_DV', 'MATRIZ_FILIAL', 'NOME_FANTASIA',
    'SITUACAO_CADASTRAL', 'DATA_SITUACAO', 'MOTIVO_SITUACAO',
    'CNAE_PRINCIPAL', 'CNAES_SECUNDARIOS', 
    'TIPO_LOGRADOURO', 'LOGRADOURO', 'NUMERO', 'COMPLEMENTO', 'BAIRRO', 
    'CEP', 'UF', 'COD_MUNICIPIO',
    'DDD', 'TELEFONE', 'FAX', 'FAX_COMPLEMENTO', 'COLUNA_VAZIA_EMAIL_POS', 'EMAIL'
]