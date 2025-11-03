# enrich_geo.py

import pandas as pd
import os
import pandas_gbq
from config import PROCESSED_DATA_PATH

# Substitua pelas suas credenciais e nome de Dataset
PROJECT_ID = "[SEU_ID_DE_PROJETO_AQUI]" 
DATASET_ID = "[SEU_DATASET_DE_TRABALHO_AQUI]" 

OUTPUT_FILE = os.path.join(PROCESSED_DATA_PATH, 'prospects_com_geo.parquet')
TEMP_TABLE_NAME = 'temp_prospect_ceps_to_join' 
TEMP_TABLE_ID = f'{DATASET_ID}.{TEMP_TABLE_NAME}' 

def add_lat_lng_by_cep():
    """
    Executa a geocodificação via BigQuery usando tabela temporária para escalabilidade.
    """
    prospects_file = os.path.join(PROCESSED_DATA_PATH, 'prospects_varejo_construcao.parquet')
    
    if not os.path.exists(prospects_file):
        print(f"ERRO: O arquivo de prospects '{prospects_file}' não foi encontrado. Rode o main.py primeiro.")
        return

    # 1. Carrega CEPs únicos e prepara para upload
    df_prospects = pd.read_parquet(prospects_file)
    df_ceps_to_upload = pd.DataFrame(
        df_prospects['CEP'].astype(str).str.replace(r'[^\d]', '', regex=True).unique(), 
        columns=['cep_join_key']
    ).dropna()
    
    if DATASET_ID == "[SEU_DATASET_DE_TRABALHO_AQUI]":
        print("ERRO CRÍTICO: Por favor, configure o DATASET_ID no enrich_geo.py.")
        return

    # 2. Upload da Tabela Temporária
    pandas_gbq.to_gbq(
        df_ceps_to_upload, 
        TEMP_TABLE_ID, 
        project_id=PROJECT_ID, 
        if_exists='replace'
    )

    # 3. Consulta SQL (JOIN)
    sql_query = f"""
    SELECT
        t1.cep,
        ST_Y(t1.centroide) AS LATITUDE,
        ST_X(t1.centroide) AS LONGITUDE
    FROM
        `basedosdados.br_bd_diretorios_brasil.cep` AS t1
    INNER JOIN
        `{PROJECT_ID}.{TEMP_TABLE_ID}` AS t2
    ON
        t1.cep = t2.cep_join_key
    WHERE
        t1.centroide IS NOT NULL
    """
    
    # 4. Executa a consulta e faz o merge
    df_cep_lookup = pandas_gbq.read_gbq(sql_query, project_id=PROJECT_ID)
    df_cep_lookup = df_cep_lookup.rename(columns={'cep': 'CEP'})
    
    df_enriched = pd.merge(df_prospects, df_cep_lookup, on='CEP', how='left')
    
    df_enriched.to_parquet(OUTPUT_FILE, index=False)
    
    geocoded_rows = df_enriched['LATITUDE'].notna().sum()
    total_found = len(df_enriched)
    percentage_geocoded = (geocoded_rows / total_found) * 100
    
    print(f"\nENRIQUECIMENTO CONCLUÍDO. Prospects geocodificados: {geocoded_rows} de {total_found} ({percentage_geocoded:.2f}%)")

if __name__ == '__main__':
    add_lat_lng_by_cep()