import pandas as pd
import requests
from datetime import datetime
import io
import zipfile
import os

from config import CNPJS_LISTA, ARQUIVO_COTAS

print("=" * 60)
print("  COTAS HISTÓRICAS — CVM")
print("=" * 60)

ANO_INICIO = 2010   
BASE = "https://dados.cvm.gov.br/dados/FI/DOC/INF_DIARIO/DADOS"

df_existente = pd.DataFrame()
if os.path.exists(ARQUIVO_COTAS):
    try:
        df_existente = pd.read_csv(ARQUIVO_COTAS)
        df_existente["DT_COMPTC"] = pd.to_datetime(df_existente["DT_COMPTC"])
        ultima_data = df_existente["DT_COMPTC"].max()
        if pd.notnull(ultima_data):
            ANO_INICIO = ultima_data.year
            print(f"📌 Base detectada! Atualizando apenas a partir de {ANO_INICIO}.")
    except Exception as e:
        print("Aviso: Falha ao ler base existente, baixando tudo novamente.")

def gerar_competencias(ano_inicio):
    hoje = datetime.now()
    competencias = []
    ano, mes = max(ano_inicio, 2005), 1
    while True:
        if ano > hoje.year or (ano == hoje.year and mes > hoje.month): break
        competencias.append((ano, mes))
        mes += 1
        if mes > 12: mes = 1; ano += 1
    return list(reversed(competencias))

def processar_zip(conteudo):
    dfs_filtrados = []
    with zipfile.ZipFile(io.BytesIO(conteudo)) as z:
        csvs = [f for f in z.namelist() if f.lower().endswith('.csv')]
        if not csvs: return None, "sem CSV"
        
        # Lê TODOS os arquivos mensais que estiverem dentro do Zip (útil para os pacotes anuais)
        for csv_name in csvs:
            with z.open(csv_name) as f:
                try: 
                    df = pd.read_csv(f, sep=";", encoding="latin1", low_memory=False)
                    df.columns = df.columns.str.strip().str.upper()
                    col = next((c for c in ["CNPJ_FUNDO_CLASSE","CNPJ_FUNDO"] if c in df.columns), None)
                    if not col or "VL_QUOTA" not in df.columns or "DT_COMPTC" not in df.columns: continue
                    df = df[[col,"DT_COMPTC","VL_QUOTA"]].copy().rename(columns={col:"CNPJ_FUNDO"})
                    df["CNPJ_FUNDO"] = df["CNPJ_FUNDO"].astype(str).str.replace(r"\D","",regex=True).str.zfill(14)
                    df["VL_QUOTA"] = pd.to_numeric(df["VL_QUOTA"], errors="coerce")
                    df = df.dropna(subset=["VL_QUOTA"])
                    filt = df[df["CNPJ_FUNDO"].isin(CNPJS_LISTA)]
                    if not filt.empty: dfs_filtrados.append(filt)
                except Exception: pass
                
    if not dfs_filtrados: return None, "sem fundos Auroque"
    df_final_zip = pd.concat(dfs_filtrados, ignore_index=True)
    return df_final_zip, f"✅ {len(df_final_zip)} linhas"

competencias = gerar_competencias(ANO_INICIO)
total = len(competencias)
print(f"\nPeríodo: {ANO_INICIO} → hoje  ({total} competências)\n")

historico_novo = []
anos_historicos_baixados = set()

for idx, (ano, mes) in enumerate(competencias):
    if ano >= 2021:
        # ARQUIVOS MENSAIS REGULARES
        label = f"{str(mes).zfill(2)}/{ano}"
        url = f"{BASE}/inf_diario_fi_{ano}{str(mes).zfill(2)}.zip"
        print(f"[{idx+1:>3}/{total}] {label} ... ", end="", flush=True)
        try:
            r = requests.get(url, timeout=60)
            if r.status_code != 200: print("404"); continue
            df_filt, msg = processar_zip(r.content)
            print(msg)
            if df_filt is not None: historico_novo.append(df_filt)
        except Exception as e: print(f"erro: {e}")
    else:
        # PACOTES ANUAIS PESADOS (2020 PARA TRÁS)
        if ano in anos_historicos_baixados:
            continue # Se já baixou o pacote de 12 meses desse ano, pula os próximos
            
        label = f"Ano {ano} (Completo)"
        print(f"[{idx+1:>3}/{total}] {label} ... ", end="", flush=True)
        url = f"{BASE}/HIST/inf_diario_fi_{ano}.zip"
        try:
            r = requests.get(url, timeout=120)
            if r.status_code != 200: print("404"); continue
            df_filt, msg = processar_zip(r.content)
            print(msg)
            if df_filt is not None: historico_novo.append(df_filt)
            anos_historicos_baixados.add(ano) # Marca o ano como concluído
        except Exception as e: print(f"erro: {e}")

print("\n" + "=" * 60)
if historico_novo:
    df_novos = pd.concat(historico_novo, ignore_index=True)
    df_novos["DT_COMPTC"] = pd.to_datetime(df_novos["DT_COMPTC"], errors="coerce")
    
    df_final = pd.concat([df_existente, df_novos], ignore_index=True) if not df_existente.empty else df_novos
    df_final = df_final.dropna(subset=["DT_COMPTC"])
    df_final = df_final.sort_values(["CNPJ_FUNDO","DT_COMPTC"])
    df_final = df_final.drop_duplicates(subset=["CNPJ_FUNDO","DT_COMPTC"], keep="last")
    
    df_final.to_csv(ARQUIVO_COTAS, index=False)
    print(f"\n✅ Base salva com sucesso em '{ARQUIVO_COTAS}'!")
    print(f"   Registros : {len(df_final):,}")
else:
    print("\n✅ A sua base já está 100% atualizada com a CVM. Nenhum dado novo.")
print("=" * 60)