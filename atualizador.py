import pandas as pd
import requests
from datetime import datetime, timedelta
import io
import zipfile

print("Iniciando o Robô de Extração da CVM...")

# A sua lista de fundos
CNPJS_AUROQUE = [
    "55577828000107", "52282978000197", "10347493000194", "57832914000136",
    "34109809000178", "53678015000170", "42774627000140", "29813596000120",
    "36318479000156", "28767162000179", "34370777000160", "39487617000119",
    "04621721000170", "51112363000150", "39959025000152", "55994151000102",
    "59657690000107", "58893662000118", "55318040000178", "61020441000140",
    "54851094000131", "10320188000109", "18860059000115", "27928186000108",
    "22918359000185", "36017731000197", "28947266000165", "30566221000192",
    "39354762000121", "28911549000157", "10500884000105", "08830947000131",
    "34430477000129", "12082452000149", "35471498000155", "42922205000174",
    "11392165000172"
]

historico_master = []
meses_para_buscar = 12
data_atual = datetime.now()

for i in range(meses_para_buscar):
    data_alvo = data_atual - timedelta(days=30 * i)
    ano_mes = f"{data_alvo.year}{str(data_alvo.month).zfill(2)}"
    url = f"https://dados.cvm.gov.br/dados/FI/DOC/INF_DIARIO/DADOS/inf_diario_fi_{ano_mes}.zip"
    
    print(f"Baixando dados de: {data_alvo.month}/{data_alvo.year}...")
    try:
        r = requests.get(url, timeout=30)
        if r.status_code == 200:
            with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                
                arquivos_csv = [f for f in z.namelist() if f.lower().endswith('.csv')]
                
                if not arquivos_csv:
                    print(f"  ⚠️ Nenhum ficheiro CSV encontrado no ZIP de {ano_mes}.")
                    continue
                
                arquivo_alvo = arquivos_csv[0]
                
                with z.open(arquivo_alvo) as f:
                    df_mes = pd.read_csv(f, sep=";", encoding="latin1", low_memory=False)
                    df_mes.columns = df_mes.columns.str.strip().str.upper()
                    
                    # Identifica qual é a coluna correta (Padrão Antigo vs Padrão Novo CVM 175)
                    col_cnpj = None
                    if "CNPJ_FUNDO_CLASSE" in df_mes.columns:
                        col_cnpj = "CNPJ_FUNDO_CLASSE"
                    elif "CNPJ_FUNDO" in df_mes.columns:
                        col_cnpj = "CNPJ_FUNDO"

                    if col_cnpj and "VL_QUOTA" in df_mes.columns:
                        # Extrai e renomeia para um padrão único
                        df_mes = df_mes[[col_cnpj, "DT_COMPTC", "VL_QUOTA"]]
                        df_mes = df_mes.rename(columns={col_cnpj: "CNPJ_FUNDO"})
                        
                        df_mes["CNPJ_FUNDO"] = df_mes["CNPJ_FUNDO"].astype(str).str.replace(r"\D", "", regex=True).str.zfill(14)
                        
                        # Filtra apenas a Auroque
                        df_filtrado = df_mes[df_mes["CNPJ_FUNDO"].isin(CNPJS_AUROQUE)]
                        
                        if not df_filtrado.empty:
                            historico_master.append(df_filtrado)
                            print(f"  ✅ {len(df_filtrado)} linhas extraídas com sucesso.")
                        else:
                            print(f"  ⚠️ Dados extraídos, mas nenhum fundo operou neste mês.")
                    else:
                        print(f"  ❌ Colunas de CNPJ ou Cota não encontradas no ficheiro.")
        else:
            print(f"  ❌ O ficheiro de {ano_mes} ainda não está disponível na CVM (Erro 404).")
            
    except Exception as e:
        print(f"  ❌ Erro inesperado: {e}")

if historico_master:
    print("\nConsolidando a Base de Dados Auroque...")
    df_final = pd.concat(historico_master)
    df_final["DT_COMPTC"] = pd.to_datetime(df_final["DT_COMPTC"])
    df_final = df_final.sort_values(["CNPJ_FUNDO", "DT_COMPTC"])
    
    df_final.to_csv("base_fundos_auroque.csv", index=False)
    print(f"✅ SUCESSO ABSOLUTO! O ficheiro 'base_fundos_auroque.csv' foi gerado com {len(df_final)} registos.")
    print("Já pode abrir o seu Dashboard!")
else:
    print("\n❌ Falha: O ficheiro não foi gerado. Verifique os CNPJs ou a conexão.")