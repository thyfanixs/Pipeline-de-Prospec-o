# main.py

import os
from process_flow import process_estab_files, concatenate_and_merge

def main():
    """
    Executa a pipeline completa: 
    1. Processa e filtra os estabelecimentos em arquivos temporários.
    2. Concatena, faz o merge com Empresas e salva o arquivo final.
    """
    print("--- INICIANDO PIPELINE DE PROSPECÇÃO ---")
    
    # 1. Processa os arquivos ESTABELE
    parquet_paths = process_estab_files()

    if not parquet_paths:
        print("\nPipeline Encerrada: Nenhum prospect ativo encontrado.")
        return

    # 2. Concatena os temporários e faz o merge final
    total_prospects = concatenate_and_merge(
        parquet_paths, 
        'prospects_varejo_construcao.parquet'
    )

    if total_prospects > 0:
        print(f"\n✨ SUCESSO! {total_prospects} PROSPECTS SALVOS EM 'prospects_varejo_construcao.parquet'.")
    else:
        print("\nPipeline Finalizada, mas o dataset está vazio.")

if __name__ == '__main__':
    main()