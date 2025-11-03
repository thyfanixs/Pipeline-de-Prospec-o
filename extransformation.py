# transformation.py

import pandas as pd
import os
import glob
from config import (
    CNAES_ALVO, RAW_DATA_PATH, EMPRESAS_COLNAMES, EMPRESAS_DTYPES, 
    DELIMITER, ENCODING, DECIMAL, CHUNK_SIZE
)

# Mapeamento oficial das UFs para Regiões do Brasil
REGIAO_MAP = {
    'AC': 'Norte', 'AM': 'Norte', 'AP': 'Norte', 'PA': 'Norte', 'RO': 'Norte', 'RR': 'Norte', 'TO': 'Norte',
    'AL': 'Nordeste', 'BA': 'Nordeste', 'CE': 'Nordeste', 'MA': 'Nordeste', 'PB': 'Nordeste', 'PE': 'Nordeste', 'PI': 'Nordeste', 'RN': 'Nordeste', 'SE': 'Nordeste',
    'DF': 'Centro-Oeste', 'GO': 'Centro-Oeste', 'MT': 'Centro-Oeste', 'MS': 'Centro-Oeste',
    'ES': 'Sudeste', 'MG': 'Sudeste', 'RJ': 'Sudeste', 'SP': 'Sudeste',
    'PR': 'Sul', 'SC': 'Sul', 'RS': 'Sul'
}


def apply_cnae_filter(estab_df):
    """ Filtra o DataFrame de Estabelecimentos APENAS pelo CNAE PRINCIPAL. """
    estab_df['CNAE_PRINCIPAL'] = (
        estab_df['CNAE_PRINCIPAL'].astype(str)
        .str.replace(r'[^\d]', '', regex=True)
        .str.zfill(7)
    )
    filtro_principal = estab_df['CNAE_PRINCIPAL'].isin(CNAES_ALVO)
    estab_df['CNAES_SECUNDARIOS'] = estab_df['CNAES_SECUNDARIOS'].astype(str)
    
    df_filtrado = estab_df[filtro_principal].copy()
    return df_filtrado


def read_and_concatenate_files(file_keyword, cnpjs_alvo):
    """
    Lê arquivos EMPRECSV em CHUNKS e filtra pelo CNPJ Básico (solução de memória).
    """
    file_pattern = os.path.join(RAW_DATA_PATH, f'*{file_keyword}*') 
    all_files = glob.glob(file_pattern)
    
    if not all_files: return pd.DataFrame()

    list_df = []
    EMPRE_COL_INDICES = list(EMPRESAS_DTYPES.keys())
    
    for filename in all_files:
        try:
            chunks = pd.read_csv(
                filename, sep=DELIMITER, encoding=ENCODING, header=None,
                dtype=EMPRESAS_DTYPES, usecols=EMPRE_COL_INDICES, decimal=DECIMAL,
                quotechar='"', chunksize=CHUNK_SIZE, on_bad_lines='skip'
            )
            
            for chunk in chunks:
                chunk.columns = EMPRESAS_COLNAMES
                df_filtered = chunk[chunk['CNPJ_BASICO'].isin(cnpjs_alvo)].copy()
                if not df_filtered.empty:
                    list_df.append(df_filtered)
        except Exception as e:
            print(f"Erro ao ler o arquivo {filename}: {e}")
            continue

    if list_df:
        final_df = pd.concat(list_df, ignore_index=True)
        return final_df
        
    return pd.DataFrame()