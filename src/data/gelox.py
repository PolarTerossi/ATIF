import pandas as pd
import requests
import io
import ssl
import os

# ======================
# CONFIGURAÇÃO ROBUSTA
# ======================
# URL Base onde ficam os arquivos mensais separados (N_01... N_02...)
# Este diretório é mais estável que o arquivo diário.
BASE_URL_TEMPLATE = "https://noaadata.apps.nsidc.org/NOAA/G02135/north/monthly/data/N_{:02d}_extent_v3.0.csv"

ARQUIVO_SAIDA = "dados_gelo_nsidc.csv"

def coletar_gelo_modo_hacker():
    print("--- Iniciando Coleta Fragmentada (Mês a Mês) ---")
    
    # 1. Bypass de SSL (Segurança do Python vs Servidor do Governo)
    try:
        _create_unverified_https_context = ssl._create_unverified_context
    except AttributeError:
        pass
    else:
        ssl._create_default_https_context = _create_unverified_https_context

    todos_dados = []

    # 2. Loop de Janeiro (1) a Dezembro (12)
    for mes in range(1, 13):
        url = BASE_URL_TEMPLATE.format(mes)
        print(f"Baixando Mês {mes:02d} de: {url} ...")
        
        try:
            # Baixa o conteúdo
            response = requests.get(url, verify=False, timeout=10)
            
            if response.status_code == 200:
                # Converte o texto CSV para DataFrame na memória
                df_temp = pd.read_csv(io.StringIO(response.content.decode('utf-8')))
                
                # Limpa nomes das colunas (tira espaços extras)
                df_temp.columns = df_temp.columns.str.strip()
                
                # Adiciona o mês (alguns arquivos não trazem a coluna mês explícita ou trazem 'mo')
                if 'mo' not in df_temp.columns and 'month' not in df_temp.columns:
                     df_temp['mo'] = mes
                
                todos_dados.append(df_temp)
                print(f" -> Sucesso! {len(df_temp)} registros.")
            else:
                print(f" -> Falha (Erro {response.status_code}).")
                
        except Exception as e:
            print(f" -> Erro de conexão no mês {mes}: {e}")

    # 3. Consolidação
    if todos_dados:
        print("Unindo arquivos...")
        df_final = pd.concat(todos_dados, ignore_index=True)
        
        # Padronização de Colunas (O NSIDC mistura 'year' com 'year ' e 'mo' com 'month')
        df_final.columns = [c.lower().strip() for c in df_final.columns]
        
        # Filtra anos (do seu projeto pra frente)
        df_final = df_final[df_final['year'] >= 2010]
        
        # Seleciona e renomeia
        # 'extent' é a coluna chave: Extensão do gelo em Milhões de km2
        df_export = df_final[['year', 'mo', 'extent']].sort_values(by=['year', 'mo'])
        df_export.columns = ['year', 'month', 'ice_extent_mkm2']
        
        # Salva
        df_export.to_csv(ARQUIVO_SAIDA, index=False)
        print("-" * 40)
        print(f"SUCESSO TOTAL! Arquivo salvo: {ARQUIVO_SAIDA}")
        print(df_export.head())
    else:
        print("Não foi possível baixar nenhum mês. O servidor do NSIDC pode estar fora do ar.")

if __name__ == "__main__":
    coletar_gelo_modo_hacker()