# 📊 Projeto Garimpo - Pipeline de Prospecção

Pipeline de Engenharia de Dados em Python/Pandas para extrair, filtrar e enriquecer a base de dados pública de CNPJ da Receita Federal do Brasil (RFB) com dados geográficos do Google BigQuery.

## 🎯 Objetivo

Transformar milhões de registros brutos de CNPJ em uma base de prospecção limpa, filtrada por CNAE, geocodificada e pronta para análise em ferramentas de Business Intelligence (como Power BI).

## 📁 Estrutura do Projeto

```
projeto-garimpo/
├── data/
│   ├── raw/              # Arquivos CSV da Receita Federal
│   └── processed/        # Arquivos Parquet processados
├── config.py             # Configurações e mapeamento de layouts
├── transformation.py     # Lógica de filtros e transformações
├── process_flow.py       # Processamento principal e merge
├── enrich_geo.py         # Enriquecimento geográfico via BigQuery
└── main.py              # Orquestrador da pipeline
```

## 🔄 Fluxo da Pipeline

```mermaid
graph LR
    A[CSVs RFB] --> B[Filtro CNAE]
    B --> C[Filtro ATIVO]
    C --> D[Parquet Temp]
    D --> E[Merge Empresas]
    E --> F[Criar Campos]
    F --> G[Geocodificação]
    G --> H[Base Final BI]
```

## 🚀 Etapas de Processamento

### **Etapa 1: Configuração Inicial**

Definir os CNAEs alvo e estrutura dos arquivos da RFB:

```python
# config.py
CNAES_ALVO = [
    '4744099',  # Comércio varejista de materiais de construção
    '4744005',  # Lojas de departamentos ou magazines
    '4120400',  # Construção de edifícios
    # ... adicione seus CNAEs
]
```

### **Etapa 2: Processamento de Estabelecimentos**

- Leitura dos arquivos de estabelecimentos
- Filtro por **CNAE Principal** (maior precisão)
- Filtro por **Situação Cadastral ATIVA** (`'02'`)
- Salvamento temporário em formato Parquet

**Solução de Memória:** Uso de chunking para processar arquivos grandes sem esgotar RAM.

### **Etapa 3: Merge com Dados de Empresas**

- Carregamento de dados de empresas em chunks
- Filtro apenas dos CNPJs identificados na Etapa 2
- Merge para obter: Razão Social, Capital Social, Porte

### **Etapa 4: Criação de Campos Calculados**

- **REGIAO**: Mapeamento de UF → Região (Norte, Nordeste, etc.)
- **CNPJ_COMPLETO**: Concatenação de Básico + Ordem + DV
- **TELEFONE_COMPLETO**: Formatação `(DDD) Número`

### **Etapa 5: Enriquecimento Geográfico**

Geocodificação via Google BigQuery usando a base pública `basedosdados`:

1. Upload de CEPs únicos em tabela temporária
2. JOIN com tabela de coordenadas geográficas
3. Adição de colunas LATITUDE e LONGITUDE

## 📦 Dependências

```bash
pip install pandas pyarrow pandas-gbq google-cloud-bigquery
```

## ⚙️ Configuração

### 1. Baixar dados da Receita Federal

Acesse: [Dados Públicos CNPJ - RFB](https://dados.gov.br/dados/conjuntos-dados/cadastro-nacional-da-pessoa-juridica---cnpj)

Extraia os arquivos na pasta `data/raw/`

### 2. Configurar BigQuery (para geocodificação)

No arquivo `enrich_geo.py`, adicione suas credenciais:

```python
PROJECT_ID = "seu-projeto-gcp"
DATASET_ID = "seu-dataset-trabalho"
```

### 3. Ajustar CNAEs de Interesse

Edite o arquivo `config.py` com os CNAEs do seu segmento alvo.

## 🏃 Execução

```bash
# Executar pipeline completa
python main.py

# Executar apenas geocodificação (após pipeline principal)
python enrich_geo.py
```

## 📊 Colunas do Dataset Final

| Coluna | Descrição |
|--------|-----------|
| CNPJ_COMPLETO | CNPJ formatado (14 dígitos) |
| RAZAO_SOCIAL | Nome empresarial registrado |
| NOME_FANTASIA | Nome fantasia do estabelecimento |
| CNAE_PRINCIPAL | Atividade econômica principal |
| PORTE | Porte da empresa (ME, EPP, etc.) |
| CAPITAL_SOCIAL | Capital social declarado |
| REGIAO | Região geográfica (Norte, Sul, etc.) |
| UF | Unidade Federativa |
| COD_MUNICIPIO | Código IBGE do município |
| TIPO_LOGRADOURO | Tipo (Rua, Avenida, etc.) |
| LOGRADOURO | Nome da rua/avenida |
| NUMERO | Número do endereço |
| COMPLEMENTO | Complemento do endereço |
| BAIRRO | Bairro |
| CEP | CEP do estabelecimento |
| TELEFONE_COMPLETO | Telefone formatado |
| EMAIL | Email de contato |
| LATITUDE | Coordenada geográfica |
| LONGITUDE | Coordenada geográfica |

## 🎨 Integração com Power BI

1. Importar o arquivo `prospects_com_geo.parquet`
2. Criar visualizações de mapa usando LATITUDE/LONGITUDE
3. Aplicar filtros por REGIAO, UF, PORTE, CNAE_PRINCIPAL
4. Criar dashboards de prospecção comercial

## 🔍 Decisões Técnicas

### Por que filtrar apenas por CNAE Principal?

CNAEs secundários podem incluir atividades marginais. Usar apenas o CNAE principal garante maior precisão na segmentação.

### Por que Parquet ao invés de CSV?

- Compressão superior (economia de ~70% de espaço)
- Leitura/escrita mais rápida
- Preserva tipos de dados
- Otimizado para análise de dados

### Por que usar tabela temporária no BigQuery?

Para processar milhões de CEPs, uma query JOIN direta seria ineficiente. A tabela temporária permite:
- Indexação automática
- Otimização do plano de execução
- Escalabilidade

## 📈 Performance

Em um dataset com ~50 milhões de estabelecimentos:

- **Tempo de processamento**: ~45 minutos (depende do hardware)
- **Redução de dados**: ~99% (filtros CNAE + ATIVO)
- **Taxa de geocodificação**: ~85-90% dos CEPs
- **Arquivo final**: ~500MB (Parquet comprimido)

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para:

- Reportar bugs
- Sugerir novas funcionalidades
- Enviar pull requests

## 📄 Licença

Este projeto é disponibilizado sob a licença MIT.

## ⚠️ Avisos Importantes

- Os dados da Receita Federal são públicos e de livre utilização
- Respeite a LGPD ao utilizar dados pessoais para prospecção
- A geocodificação via BigQuery pode gerar custos (consulte a documentação do GCP)
- Mantenha suas credenciais do Google Cloud seguras (use variáveis de ambiente)

## 📞 Contato

Para dúvidas ou sugestões, abra uma issue no GitHub.

---

**Desenvolvido com ❤️ para facilitar a prospecção comercial baseada em dados públicos.**
