# process_flow.py

import pandas as pd
import os
import glob
from config import (
    RAW_DATA_PATH, PROCESSED_DATA_PATH, ENCODING, DELIMITER, DECIMAL,
    ESTAB_DTYPES, ESTAB_COLNAMES, ESTAB_COL_INDICES
)
from transformation import apply_cnae_filter, read_and_concatenate_files, REGIAO_MAP 

def process_estab_files():
    """
    FASE 1: Processa os arquivos de Estabelecimentos, filtrando por ATIVA ('02').
    """
    file_keyword = 'ESTABELE'
    file_pattern = os.path.join(RAW_DATA_PATH, f'*{file_keyword}*')
    all_files = glob.glob(file_pattern)

    if not all_files: return []

    os.makedirs(PROCESSED_DATA_PATH, exist_ok=True)
    processed_parquet_paths = []

    for filename in all_files:
        temp_parquet_name = f"temp_{os.path.basename(filename).replace('.', '_')}.parquet"
        output_path = os.path.join(PROCESSED_DATA_PATH, temp_parquet_name)

        try:
            df = pd.read_csv(
                filename, sep=DELIMITER, encoding=ENCODING, header=None,
                dtype=ESTAB_DTYPES, usecols=ESTAB_COL_INDICES, decimal=DECIMAL,
                quotechar='"', on_bad_lines='skip'
            )
            df.columns = ESTAB_COLNAMES
            df_filtered = apply_cnae_filter(df)

            if df_filtered.empty: continue

            # FILTRO CRÍTICO: SITUAÇÃO CADASTRAL ATIVA É '02'
            df_filtered['SITUACAO_CADASTRAL'] = df_filtered['SITUACAO_CADASTRAL'].astype(str).str.strip()
            df_final = df_filtered[df_filtered['SITUACAO_CADASTRAL'] == '02'].copy()

            if df_final.empty: continue

            df_final.to_parquet(output_path, engine='pyarrow', index=False)
            processed_parquet_paths.append(output_path)
        except Exception as e:
            print(f"Erro fatal ao processar o arquivo {filename}: {e}")
            continue

    return processed_parquet_paths


def concatenate_and_merge(parquet_paths, final_output_name):
    """
    FASE 2: Concatena, faz o merge, cria o campo REGIAO e formata o TELEFONE/EMAIL.
    """
    if not parquet_paths: return 0
    list_df = [pd.read_parquet(p) for p in parquet_paths]
    df_prospects_raw = pd.concat(list_df, ignore_index=True)
    for p in parquet_paths: os.remove(p) 

    # 1. CRIA COLUNA REGIAO
    df_prospects_raw['REGIAO'] = df_prospects_raw['UF'].map(REGIAO_MAP)

    # 2. Carrega Empresas (Solução de Memória)
    cnpjs_alvo = df_prospects_raw['CNPJ_BASICO'].unique()
    df_empresas = read_and_concatenate_files('EMPRE', cnpjs_alvo)
    
    if df_empresas.empty:
        df_prospects_raw.to_parquet(os.path.join(PROCESSED_DATA_PATH, final_output_name), engine='pyarrow', index=False)
        return len(df_prospects_raw)
        
    df_empresas_filtrada = df_empresas[df_empresas['CNPJ_BASICO'].isin(cnpjs_alvo)]
    
    # Merge
    df_final = pd.merge(
        df_prospects_raw,
        df_empresas_filtrada[['CNPJ_BASICO', 'RAZAO_SOCIAL', 'CAPITAL_SOCIAL', 'PORTE']],
        on='CNPJ_BASICO', how='left'
    )
    
    # 3. CRIA CNPJ COMPLETO E TELEFONE COMPLETO FORMATADO
    df_final['CNPJ_COMPLETO'] = df_final['CNPJ_BASICO'] + df_final['CNPJ_ORDEM'] + df_final['CNPJ_DV']
    df_final['TELEFONE_COMPLETO'] = (
        '(' + df_final['DDD'].astype(str) + ') ' + df_final['TELEFONE'].astype(str)
    ).str.replace(r'\(nan\) nan', '', regex=True).str.strip()
    
    # 4. FILTRA E SALVA AS COLUNAS FINAIS (Limpa colunas temporárias/vazias)
    colunas_finais = [
        'CNPJ_COMPLETO', 'NOME_FANTASIA', 'RAZAO_SOCIAL', 'CNAE_PRINCIPAL', 'PORTE',
        'CAPITAL_SOCIAL', 'REGIAO', 'UF', 'COD_MUNICIPIO', 
        'TIPO_LOGRADOURO', 'LOGRADOURO', 'NUMERO', 'COMPLEMENTO', 'BAIRRO', 'CEP',
        'TELEFONE_COMPLETO', 'EMAIL'
    ]
    
    colunas_existentes = [col for col in colunas_finais if col in df_final.columns]
    df_final = df_final[colunas_existentes]
    
    output_file = os.path.join(PROCESSED_DATA_PATH, final_output_name)
    df_final.to_parquet(output_file, engine='pyarrow', index=False)
    
    return len(df_final)