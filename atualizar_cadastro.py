import pandas as pd
import requests
import io
import zipfile
import os

from config import CNPJS_LISTA, ARQUIVO_CADASTRO

print("=" * 60)
print("  CADASTRO DE FUNDOS — CVM")
print("=" * 60)

def limpar_cnpj(s): return str(s).replace(".","").replace("/","").replace("-","").strip().zfill(14)
def fmt_taxa(val):
    try:
        v = float(str(val).replace(",",".").strip())
        return "Não há" if v == 0 else f"{v:.2f}% a.a.".replace(".",",")
    except: return str(val).strip() if str(val).strip() not in ("","nan","None") else "Consultar"
def fmt_prazo(val):
    try: return f"D+{int(float(str(val).replace(',','.').strip()))}"
    except: return str(val).strip() if str(val).strip() not in ("","nan","None") else "Consultar"
def fmt_publico(val):
    s = str(val).strip().lower()
    if not s or s in ("nan","none",""): return "Consultar"
    if "profissional" in s: return "Investidor Profissional"
    if "qualificado"  in s: return "Investidor Qualificado"
    if "geral" in s or "público" in s: return "Investidor Geral"
    return str(val).strip()

cadastro = {cnpj: {"CNPJ_FUNDO": cnpj, "nome": "", "categoria": "Fundo de Investimento", "publico": "Consultar", "taxa_adm": "Consultar", "taxa_perf": "Consultar", "cot_app": "D+0", "cot_res": "Consultar", "liq": "Consultar", "fonte": ""} for cnpj in CNPJS_LISTA}

def preencher(d, row):
    for c in ["DENOM_SOCIAL","NOME_FUNDO","NOME_CLASSE"]:
        if c in row.index and pd.notna(row[c]): d["nome"] = str(row[c]).strip(); break
    for c in ["CLASSE","CLASSIFICACAO","TIPO_FUNDO"]:
        if c in row.index and pd.notna(row[c]): d["categoria"] = str(row[c]).strip(); break
    for c in ["PUBLICO_ALVO"]:
        if c in row.index and pd.notna(row[c]): d["publico"] = fmt_publico(row[c]); break
    for c in ["TAXA_ADM","TAXA_ADMINISTRACAO"]:
        if c in row.index and pd.notna(row[c]) and str(row[c]) != "0": d["taxa_adm"] = fmt_taxa(row[c]); break
    for c in ["TAXA_PERFM","TAXA_PERFORMANCE"]:
        if c in row.index and pd.notna(row[c]): d["taxa_perf"] = fmt_taxa(row[c]); break

print("\n[1/2] cad_fi.csv ...")
try:
    r = requests.get("https://dados.cvm.gov.br/dados/FI/CAD/DADOS/cad_fi.csv", timeout=60)
    if r.status_code == 200:
        df = pd.read_csv(io.BytesIO(r.content), sep=";", encoding="latin1", low_memory=False)
        df.columns = df.columns.str.strip().str.upper()
        if "CNPJ_FUNDO" in df.columns:
            df["CNPJ_FUNDO"] = df["CNPJ_FUNDO"].apply(limpar_cnpj)
            for _, row in df[df["CNPJ_FUNDO"].isin(CNPJS_LISTA)].iterrows():
                cnpj = str(row["CNPJ_FUNDO"]).zfill(14)
                preencher(cadastro[cnpj], row)
                cadastro[cnpj]["fonte"] = "cad_fi"
except: pass

print("\n[2/2] registro_fundo_classe.zip ...")
try:
    r2 = requests.get("https://dados.cvm.gov.br/dados/FI/CAD/DADOS/registro_fundo_classe.zip", timeout=60)
    if r2.status_code == 200:
        with zipfile.ZipFile(io.BytesIO(r2.content)) as z:
            for nome_arq in [f for f in z.namelist() if f.endswith(".csv")]:
                with z.open(nome_arq) as f:
                    df_tmp = pd.read_csv(f, sep=";", encoding="latin1", low_memory=False)
                    df_tmp.columns = df_tmp.columns.str.strip().str.upper()
                    for col in [c for c in df_tmp.columns if "CNPJ" in c]:
                        df_tmp[col] = df_tmp[col].apply(limpar_cnpj)
                        for _, row in df_tmp[df_tmp[col].isin(CNPJS_LISTA)].iterrows():
                            cnpj = str(row[col]).zfill(14)
                            preencher(cadastro[cnpj], row)
                            cadastro[cnpj]["fonte"] = "RCVM175"
except: pass

df_saida = pd.DataFrame(list(cadastro.values()))
df_saida.to_csv(ARQUIVO_CADASTRO, index=False)
print(f"\n✅ Salvo com sucesso no seu diretório: {ARQUIVO_CADASTRO}")