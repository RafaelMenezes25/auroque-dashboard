import streamlit as st
import pandas as pd
import requests
from datetime import datetime, timedelta, date
from dateutil.relativedelta import relativedelta
import os

from config import LISTA_MESTRA, ARQUIVO_COTAS, ARQUIVO_CADASTRO

st.set_page_config(page_title="Auroque Funds | Portal Institucional", layout="wide", initial_sidebar_state="expanded")

# ── CSS (Design Premium: Black, Gold & White + Abas) ──
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap');
#MainMenu {visibility: hidden;} footer {visibility: hidden;} header {background-color: transparent !important;}

.stApp { background-color: #0A0A0A !important; }

/* Proteção ABSOLUTA para a setinha do painel não virar texto */
[data-testid="collapsedControl"] { color: #C5A059 !important; }
.material-symbols-rounded, .material-icons { font-family: 'Material Symbols Rounded' !important; }

[data-testid="stSidebar"] { background-color: #000000 !important; border-right: 1px solid #C5A059 !important; }
[data-testid="stSidebar"], [data-testid="stSidebar"] p, [data-testid="stSidebar"] div, [data-testid="stSidebar"] label { color: #FFFFFF !important; }

[data-testid="stSidebar"] [data-baseweb="tag"] { background-color: #C5A059 !important; }
[data-testid="stSidebar"] [data-baseweb="tag"] *, [data-testid="stSidebar"] [data-baseweb="tag"] span { color: #000000 !important; font-weight: 700 !important; }

[data-testid="stSidebar"] input, 
[data-testid="stSidebar"] [data-baseweb="select"] > div:first-child, 
[data-testid="stSidebar"] [data-baseweb="input"] { background-color: #111111 !important; border: 1px solid #C5A059 !important; color: #FFFFFF !important; }
[data-testid="stSidebar"] [data-baseweb="select"] span { color: #FFFFFF !important; font-weight: 600 !important; }

[data-baseweb="popover"] ul, [data-baseweb="menu"] ul { background-color: #111111 !important; border: 1px solid #333333 !important; }
[data-baseweb="popover"] li, [data-baseweb="menu"] li, [data-baseweb="menu"] span { color: #FFFFFF !important; font-weight: 500 !important; }
[data-baseweb="menu"] li:hover { background-color: #C5A059 !important; color: #000000 !important; }
[data-baseweb="menu"] li:hover span { color: #000000 !important; }

/* Customização das Abas (Tabs) para o tema Black & Gold */
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] { background-color: #111111 !important; border-radius: 4px 4px 0 0 !important; padding: 10px 20px !important; color: #A3A3A3 !important; border: 1px solid #333333 !important; border-bottom: none !important; font-family: 'Inter', sans-serif !important; font-weight: 600 !important; }
.stTabs [aria-selected="true"] { background-color: #C5A059 !important; color: #000000 !important; border-color: #C5A059 !important; }
.stTabs [data-baseweb="tab-highlight"] { display: none; }

/* Textos gerais */
.stApp p, .stApp label, .stApp li { font-family: 'Inter', sans-serif !important; color: #E5E5E5 !important; }
h1, h2, h3 { font-family: 'Cormorant Garamond', serif !important; color: #C5A059 !important; }

div[data-testid="stMetricValue"] { color: #FFFFFF !important; font-family: 'Cormorant Garamond', serif !important; font-weight: 700 !important; font-size: 1.6rem !important; }
div[data-testid="stMetricLabel"] { color: #A3A3A3 !important; font-size: 0.72rem !important; text-transform: uppercase; letter-spacing: 0.5px; }
div[data-testid="stMetricDelta"] > div { font-family: 'Inter', sans-serif !important; font-weight: 700 !important; }
div[data-testid="stMetricDelta"] svg { display: none; }

div[data-testid="stVerticalBlock"] div[style*="flex-direction: column;"] > div[data-testid="stVerticalBlock"] { 
    background-color: #111111 !important; padding: 22px !important; border-radius: 6px !important; border: 1px solid #222222 !important; box-shadow: 0 4px 12px rgba(0,0,0,0.5) !important; 
}
</style>
""", unsafe_allow_html=True)

# ── FUNÇÕES DE DADOS ──
@st.cache_data(ttl=3600)
def carregar_cadastro_cvm():
    if not os.path.exists(ARQUIVO_CADASTRO): return {}
    try:
        df = pd.read_csv(ARQUIVO_CADASTRO, encoding='utf-8', sep=None, engine='python')
    except:
        try:
            df = pd.read_csv(ARQUIVO_CADASTRO, encoding='latin1', sep=None, engine='python')
        except: return {}
        
    try:
        cnpj_col = next((c for c in df.columns if 'cnpj' in c.lower()), None)
        if not cnpj_col: return {}
        
        df[cnpj_col] = df[cnpj_col].astype(str).str.replace(r'\D', '', regex=True).str.zfill(14)
        
        col_adm = next((c for c in df.columns if 'adm' in c.lower() and 'tax' in c.lower()), None)
        if not col_adm: col_adm = next((c for c in df.columns if 'adm' in c.lower()), None)
        
        col_perf = next((c for c in df.columns if 'perf' in c.lower() and 'tax' in c.lower()), None)
        if not col_perf: col_perf = next((c for c in df.columns if 'perf' in c.lower()), None)

        resultado = {}
        for _, row in df.iterrows():
            t_adm = str(row[col_adm]).strip() if col_adm and pd.notna(row[col_adm]) else ""
            t_perf = str(row[col_perf]).strip() if col_perf and pd.notna(row[col_perf]) else ""
            
            if t_adm and t_adm.replace('.','',1).replace(',','',1).isdigit(): t_adm += "% a.a."
            if t_perf and t_perf.replace('.','',1).replace(',','',1).isdigit(): t_perf += "%"

            resultado[row[cnpj_col]] = { "taxa_adm": t_adm, "taxa_perf": t_perf }
        return resultado
    except: return {}

@st.cache_data(ttl=3600)
def carregar_planilha_mesa():
    arquivos = ["planilha_mesa.csv", "fundos.xlsx - Plan2.csv"]
    arquivo_certo = None
    for arq in arquivos:
        if os.path.exists(arq):
            arquivo_certo = arq
            break
            
    if not arquivo_certo: return None 
    
    try:
        df = pd.read_csv(arquivo_certo, sep=None, engine='python', encoding='utf-8-sig')
    except:
        try:
            df = pd.read_csv(arquivo_certo, sep=None, engine='python', encoding='latin1')
        except: return {}
        
    try:
        df['CNPJ'] = df['CNPJ'].astype(str).str.replace(r'\D', '', regex=True).str.zfill(14)
        res = {}
        for _, row in df.iterrows():
            cnpj = row['CNPJ']
            res[cnpj] = {
                "obs_mesa": str(row.get("Observação da Mesa", "")).strip(),
                "liq_mesa": str(row.get("Prazo de liquidação (D+)", "")).strip(),
                "publico_mesa": str(row.get("Público", "")).strip(),
                "classe_mesa": str(row.get("Classe", "")).strip(),
                "subclasse_mesa": str(row.get("Subclasse", "")).strip(),
                "estrategia_mesa": str(row.get("Estratégia Principal", "")).strip(),
                "taxa_adm_mesa": str(row.get("Taxa de Administração", "")).strip(),
                "taxa_perf_mesa": str(row.get("Taxa de Performance", "")).strip(),
                "tipo_mesa": str(row.get("Tipo", "")).strip()
            }
        return res
    except: return {}

def info(cnpj):
    cvm = carregar_cadastro_cvm()
    mesa = carregar_planilha_mesa() or {}
    
    resultado = { "categoria": "Fundo", "tipo": "Fundo", "publico": "Consultar", "taxa_adm": "Consultar", "taxa_perf": "Consultar", "liq": "Consultar", "obs": "", "estrategia": "", "subclasse": "" }
    
    if cnpj in cvm:
        if cvm[cnpj].get("taxa_adm") and cvm[cnpj]["taxa_adm"] not in ("nan", "None", ""): resultado["taxa_adm"] = cvm[cnpj]["taxa_adm"]
        if cvm[cnpj].get("taxa_perf") and cvm[cnpj]["taxa_perf"] not in ("nan", "None", ""): resultado["taxa_perf"] = cvm[cnpj]["taxa_perf"]

    dados_mesa = mesa.get(cnpj, {})
    if dados_mesa:
        if dados_mesa.get("taxa_adm_mesa") and dados_mesa["taxa_adm_mesa"] not in ("nan", "None", ""): resultado["taxa_adm"] = dados_mesa["taxa_adm_mesa"]
        if dados_mesa.get("taxa_perf_mesa") and dados_mesa["taxa_perf_mesa"] not in ("nan", "None", ""): resultado["taxa_perf"] = dados_mesa["taxa_perf_mesa"]

        if dados_mesa.get("liq_mesa") and dados_mesa["liq_mesa"] not in ("nan", "None", ""): 
            liq_val = dados_mesa["liq_mesa"].replace(".0", "")
            resultado["liq"] = f"D+{liq_val}"
            
        if dados_mesa.get("publico_mesa") and dados_mesa["publico_mesa"] not in ("nan", "None", ""): resultado["publico"] = dados_mesa["publico_mesa"]
        if dados_mesa.get("classe_mesa") and dados_mesa["classe_mesa"] not in ("nan", "None", ""): resultado["categoria"] = dados_mesa["classe_mesa"]
        
        tipo_lido = dados_mesa.get("tipo_mesa", "").replace("nan", "")
        resultado["tipo"] = tipo_lido if tipo_lido else resultado["categoria"]
            
        resultado["estrategia"] = dados_mesa.get("estrategia_mesa", "").replace("nan", "")
        resultado["subclasse"] = dados_mesa.get("subclasse_mesa", "").replace("nan", "")
        resultado["obs"] = dados_mesa.get("obs_mesa", "").replace("nan", "")
            
    return resultado

@st.cache_data(ttl=86400)
def serie_bcb(sid, inicio_str):
    try:
        dt0 = pd.to_datetime(inicio_str) - timedelta(days=10)
        url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{sid}/dados?formato=json&dataInicial={dt0.strftime('%d/%m/%Y')}&dataFinal={datetime.now().strftime('%d/%m/%Y')}"
        df = pd.DataFrame(requests.get(url, timeout=15).json())
        df['data'] = pd.to_datetime(df['data'], dayfirst=True)
        df['valor'] = pd.to_numeric(df['valor'])
        return df.sort_values('data').set_index('data')['valor']
    except: return pd.Series(dtype=float)

@st.cache_data(ttl=86400)
def bench_yahoo(ticker, inicio_str):
    try:
        import yfinance as yf
        dt0 = pd.to_datetime(inicio_str)
        start = (dt0 - timedelta(days=5)).strftime("%Y-%m-%d")
        df = yf.download(ticker, start=start, progress=False, auto_adjust=True)
        if df.empty: return pd.Series(dtype=float)
        s = df["Close"].squeeze()
        s.index = pd.to_datetime(s.index).tz_localize(None)
        s = s[s.index >= dt0].dropna().sort_index()
        return (s / s.iloc[0] - 1) * 100 if not s.empty else pd.Series(dtype=float)
    except: return pd.Series(dtype=float)

def bench(nome, inicio_str):
    try:
        dt0 = pd.to_datetime(inicio_str)
        if nome in ("CDI", "Selic"):
            s = serie_bcb(11 if nome == "CDI" else 1178, inicio_str) / 100
            s.index = pd.to_datetime(s.index).tz_localize(None)
            s = s[s.index >= dt0].dropna().sort_index()
            return ((1 + s).cumprod() - 1) * 100 if not s.empty else pd.Series(dtype=float)
        elif nome == "IPCA":
            s = serie_bcb(433, inicio_str) / 100
            s.index = pd.to_datetime(s.index).tz_localize(None)
            idx = pd.date_range(s.index[0], pd.Timestamp.now().normalize(), freq='D')
            s = s.reindex(idx).fillna(0)
            s = s[s.index >= dt0].sort_index()
            return ((1 + s).cumprod() - 1) * 100 if not s.empty else pd.Series(dtype=float)
        elif nome == "Ibovespa": return bench_yahoo("^BVSP", inicio_str)
        elif nome == "IMA-B": return bench_yahoo("IMAB11.SA", inicio_str)
    except: pass
    return pd.Series(dtype=float)

@st.cache_data(ttl=3600)
def cotas_base(cnpj):
    if not os.path.exists(ARQUIVO_COTAS): return None
    try:
        df = pd.read_csv(ARQUIVO_COTAS)
        df['CNPJ_FUNDO'] = df['CNPJ_FUNDO'].astype(str).str.zfill(14)
        df['DT_COMPTC'] = pd.to_datetime(df['DT_COMPTC'])
        f = df[df['CNPJ_FUNDO'] == cnpj].copy()
        if f.empty: return None
        f = f.sort_values('DT_COMPTC').set_index('DT_COMPTC')
        f['VL_QUOTA'] = pd.to_numeric(f['VL_QUOTA'], errors='coerce')
        return f['VL_QUOTA'].dropna()
    except: return None

mesa_global = carregar_planilha_mesa() or {}
def pegar_tipo(cnpj):
    t = mesa_global.get(cnpj, {}).get("tipo_mesa", "Outros")
    return "Outros" if t in ("nan", "", "None", None) else t

todos_os_tipos = sorted(list(set([pegar_tipo(c) for c in LISTA_MESTRA.keys()])))

BM_COR = {"CDI":"#3B82F6","Selic":"#8B5CF6","IPCA":"#10B981","IMA-B":"#F59E0B","Ibovespa":"#EF4444"}
CORES_FUNDOS = ["#C5A059", "#FFFFFF", "#A3A3A3", "#D4AF37", "#B08D57", "#8A9A5B", "#4A5D23", "#9C9C9C"]
MESES_PT = {1:"jan",2:"fev",3:"mar",4:"abr",5:"mai",6:"jun",7:"jul",8:"ago",9:"set",10:"out",11:"nov",12:"dez"}

if mesa_global == {}:
    st.error("⚠️ **Atenção:** A sua planilha com os dados da mesa não foi encontrada na pasta!")

# ── SIDEBAR ──
with st.sidebar:
    try:
        st.image("Auroque logo.png", use_container_width=True)
    except:
        st.markdown("<div style='text-align:center;margin-bottom:20px;margin-top:6px;'><div style='color:#C5A059;font-size:24px;font-weight:800;letter-spacing:3px;font-family:\"Cormorant Garamond\",serif;'>AUROQUE</div><div style='color:#FFFFFF;font-size:10px;letter-spacing:4px;margin-top:-2px;opacity:0.7;'>INVESTIMENTOS</div></div>", unsafe_allow_html=True)
    
    st.markdown("<hr style='border:none;border-top:1px solid #C5A059;opacity:0.4;margin-bottom:14px;margin-top:5px;'>", unsafe_allow_html=True)
    
    st.markdown("<div style='color:#FFFFFF;font-size:11px;letter-spacing:1px;opacity:0.6;margin-bottom:4px;'>FILTRAR POR TIPO</div>", unsafe_allow_html=True)
    tipos_selecionados = st.multiselect("Filtro", todos_os_tipos, default=todos_os_tipos, label_visibility="collapsed")
    
    fundos_filtrados = [c for c in LISTA_MESTRA.keys() if pegar_tipo(c) in tipos_selecionados]
    
    st.markdown("<hr style='border:none;border-top:1px solid #C5A059;opacity:0.2;margin:12px 0;'>", unsafe_allow_html=True)
    st.markdown("<div style='color:#FFFFFF;font-size:11px;letter-spacing:1px;opacity:0.6;margin-bottom:4px;'>COMPARAR FUNDOS</div>", unsafe_allow_html=True)
    
    cnpjs_selecionados = st.multiselect("s", fundos_filtrados, format_func=lambda x: LISTA_MESTRA[x], default=[fundos_filtrados[0]] if fundos_filtrados else [], label_visibility="collapsed")
    
    st.markdown("<hr style='border:none;border-top:1px solid #C5A059;opacity:0.2;margin:12px 0;'>", unsafe_allow_html=True)
    st.markdown("<div style='color:#FFFFFF;font-size:11px;letter-spacing:1px;opacity:0.6;margin-bottom:4px;'>BENCHMARKS</div>", unsafe_allow_html=True)
    bms = st.multiselect("bm", list(BM_COR.keys()), default=["CDI"], label_visibility="collapsed")
    
    st.markdown("<hr style='border:none;border-top:1px solid #C5A059;opacity:0.2;margin:12px 0;'>", unsafe_allow_html=True)
    st.markdown("<div style='color:#FFFFFF;font-size:11px;letter-spacing:1px;opacity:0.6;margin-bottom:4px;'>PERÍODO</div>", unsafe_allow_html=True)
    periodo = st.selectbox("p", ["Desde o início","12 meses","24 meses","Personalizado"], index=0, label_visibility="collapsed")
    d_ini = d_fim = None
    if periodo == "Personalizado":
        d_ini = st.date_input("DE", value=date(2010,1,1))
        d_fim = st.date_input("ATÉ", value=date.today())

# ── MAIN ──
if not cnpjs_selecionados:
    st.warning("Selecione pelo menos um fundo no menu lateral para visualizar.")
else:
    col_logo, col_titulo = st.columns([1, 8])
    with col_logo:
        try:
            st.image("Auroque logo.png", width=80)
        except: pass
            
    with col_titulo:
        if len(cnpjs_selecionados) == 1:
            nome_cabecalho = LISTA_MESTRA[cnpjs_selecionados[0]]
            inf_cabecalho = info(cnpjs_selecionados[0])
            badges = f"<span style='background:#1A1A1A;color:#C5A059;border:1px solid #C5A059;padding:4px 12px;border-radius:3px;font-size:11px;font-weight:700;'>{inf_cabecalho['tipo'].upper()}</span>"
        else:
            nome_cabecalho = f"Comparativo: {len(cnpjs_selecionados)} Fundos Selecionados"
            badges = f"<span style='background:#1A1A1A;color:#C5A059;border:1px solid #C5A059;padding:4px 12px;border-radius:3px;font-size:11px;font-weight:700;'>ANÁLISE COMPARATIVA MULTI-ATIVOS</span>"

        st.markdown(f"""
        <div style='display:flex;align-items:center;gap:10px;margin-bottom:6px;margin-top:0px;flex-wrap:wrap;'>
          {badges}
        </div>
        <div style='font-family:"Cormorant Garamond",serif;font-size:34px;font-weight:700;color:#FFFFFF;line-height:1.1;'>{nome_cabecalho}</div>
        <div style='color:#A3A3A3;font-size:13px;margin-top:4px;'>Consultoria Premium &bull; Auroque Investimentos</div>
        """, unsafe_allow_html=True)
        
    st.write("<br>", unsafe_allow_html=True)

    # ── A MÁGICA DO ALINHAMENTO DE DATAS ──
    dfs_raw = {}
    for cnpj in cnpjs_selecionados:
        sc = cotas_base(cnpj)
        if sc is not None and not sc.empty:
            sc.index = pd.to_datetime(sc.index).tz_localize(None)
            sc = sc.sort_index()
            
            if periodo == "Personalizado" and d_ini and d_fim: sf = sc[(sc.index >= pd.Timestamp(d_ini)) & (sc.index <= pd.Timestamp(d_fim))]
            elif periodo == "12 meses": sf = sc[sc.index >= pd.Timestamp(datetime.now().date()) - relativedelta(months=12)]
            elif periodo == "24 meses": sf = sc[sc.index >= pd.Timestamp(datetime.now().date()) - relativedelta(months=24)]
            else: sf = sc
            
            if not sf.empty:
                dfs_raw[cnpj] = sf

    dfs_fundos = []
    if dfs_raw:
        data_inicio_comum = max([df.index[0] for df in dfs_raw.values()])
        
        for cnpj, sf in dfs_raw.items():
            sf_comum = sf[sf.index >= data_inicio_comum]
            if not sf_comum.empty:
                retorno_normalizado = ((sf_comum / sf_comum.iloc[0]) - 1) * 100
                retorno_normalizado.name = LISTA_MESTRA[cnpj]
                dfs_fundos.append(retorno_normalizado)

    if dfs_fundos:
        df_p = pd.concat(dfs_fundos, axis=1).sort_index()
        df_p = df_p.ffill().fillna(0)
        
        dt_i = df_p.index[0]
        dt_f = df_p.index[-1]
        ini_str = str(dt_i.date())
        
        for bm in bms:
            s = bench(bm, ini_str)
            if s is not None and not s.empty: 
                s.index = pd.to_datetime(s.index).tz_localize(None)
                s = s[s.index >= dt_i].sort_index()
                if not s.empty: df_p[bm] = s - s.iloc[0]
        
        df_p = df_p.ffill().dropna(axis=1, how='all')
        if periodo == "Personalizado" and d_fim: df_p = df_p[df_p.index <= pd.Timestamp(d_fim)]
        
        import altair as alt
        dr = df_p.reset_index().rename(columns={df_p.index.name or 'index': "Data"})
        dl = dr.melt(id_vars="Data", value_vars=[c for c in dr.columns if c != "Data"], var_name="Série", value_name="Retorno (%)")
        
        dom = [LISTA_MESTRA[c] for c in cnpjs_selecionados if LISTA_MESTRA[c] in df_p.columns] + [b for b in bms if b in df_p.columns]
        cores_ativas = [CORES_FUNDOS[i % len(CORES_FUNDOS)] for i in range(len(cnpjs_selecionados))] + [BM_COR[b] for b in bms if b in df_p.columns]

        chart = (alt.Chart(dl).mark_line(strokeWidth=2.5).encode(
            x=alt.X("Data:T", axis=alt.Axis(format="%b/%y", labelAngle=-45, tickCount="month", labelFontSize=11, title=None, labelColor="#A3A3A3", tickColor="#333333", domainColor="#333333")),
            y=alt.Y("Retorno (%):Q", axis=alt.Axis(format=".1f", labelFontSize=11, title="Retorno (%)", titleFontSize=12, labelColor="#A3A3A3", tickColor="#333333", domainColor="#333333", titleColor="#A3A3A3")),
            color=alt.Color("Série:N", scale=alt.Scale(domain=dom, range=cores_ativas), legend=alt.Legend(title=None, orient="bottom", labelColor="#E5E5E5")),
            tooltip=[alt.Tooltip("Data:T", format="%d/%m/%Y", title="Data"), alt.Tooltip("Série:N"), alt.Tooltip("Retorno (%):Q", format=".2f", title="Retorno (%)")]
        ).properties(height=420, background="#111111").configure_view(strokeOpacity=0).configure_axis(grid=True, gridColor="#222222"))
        
        data_ini_real = df_p.index[0].strftime('%d/%m/%Y')
        data_fim_real = df_p.index[-1].strftime('%d/%m/%Y')
        lab = f"{data_ini_real} → {data_fim_real}"
        
        st.markdown(f"<h3 style='font-size:19px;margin-bottom:10px;'>Performance Comparativa — {lab}</h3>", unsafe_allow_html=True)
        st.altair_chart(chart, use_container_width=True, theme=None) 
        
        # ── ABAS DE DETALHES POR FUNDO ──
        st.markdown("<hr style='border:none;border-top:1px solid #333333;margin:20px 0;'>", unsafe_allow_html=True)
        st.markdown("<h3 style='font-size:19px;margin-bottom:15px;'>Ficha Técnica dos Fundos</h3>", unsafe_allow_html=True)
        
        abas = st.tabs([LISTA_MESTRA[c] for c in cnpjs_selecionados])
        
        def row(l, v, sep=True): 
            borda = "border-bottom:1px solid #333333;" if sep else ""
            return f"<div style='display:flex;justify-content:space-between;{borda}padding:7px 0;font-size:13px;'><span style='color:#A3A3A3;'>{l}</span><b style='color:#FFFFFF !important;'>{v}</b></div>"

        for i, cnpj in enumerate(cnpjs_selecionados):
            with abas[i]:
                cnpj_f = f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"
                st.markdown(f"<div style='color:#A3A3A3;font-size:13px;letter-spacing:0.5px;margin-bottom:15px;font-weight:500;'>CNPJ: {cnpj_f}</div>", unsafe_allow_html=True)
                
                f_info = info(cnpj)
                f_nome = LISTA_MESTRA[cnpj]
                rf = float(df_p[f_nome].iloc[-1]) if f_nome in df_p.columns else 0
                
                # NOVIDADE: Geração dinâmica de Alpha para TODOS os benchmarks selecionados
                bms_ok = [b for b in bms if b in df_p.columns]
                cols_metric = st.columns(1 + len(bms_ok))
                
                cols_metric[0].metric("Fundo no Período", f"{rf:.2f}%")
                
                for idx_bm, bm in enumerate(bms_ok):
                    rb = float(df_p[bm].iloc[-1])
                    alpha = rf - rb
                    cols_metric[idx_bm + 1].metric(bm, f"{rb:.2f}%", f"{alpha:+.2f}% alpha")
                    
                st.write("")
                tc1, tc2 = st.columns([2.5, 1])
                with tc1:
                    with st.container():
                        st.markdown("<h3 style='font-size:17px;'>Tese de Investimento</h3>", unsafe_allow_html=True)
                        estrategia_limpa = f_info['estrategia'] if f_info['estrategia'] not in ("nan", "None", "") else ""
                        subclasse_limpa = f_info['subclasse'] if f_info['subclasse'] not in ("nan", "None", "") else ""
                        if estrategia_limpa or subclasse_limpa:
                            st.markdown(f"<div style='margin-bottom:12px;font-size:14px;'><span style='color:#C5A059;font-weight:600;'>Subclasse:</span> <span style='color:#E5E5E5;'>{subclasse_limpa}</span> &bull; <span style='color:#C5A059;font-weight:600;'>Estratégia:</span> <span style='color:#E5E5E5;'>{estrategia_limpa}</span></div>", unsafe_allow_html=True)
                        
                        texto_tese = f_info['obs'] if f_info['obs'] not in ("nan", "None", "") else "Para detalhes adicionais sobre política de risco e alocação, consulte a lâmina oficial ou a assessoria da Auroque."
                        st.markdown(f"<p style='font-size:15px;line-height:1.7;color:#E5E5E5;'>{texto_tese}</p>", unsafe_allow_html=True)
                with tc2:
                    with st.container():
                        t_adm = f_info.get('taxa_adm', '')
                        t_perf = f_info.get('taxa_perf', '')
                        
                        tem_taxa = (t_adm and t_adm not in ('Consultar', 'nan')) or (t_perf and t_perf not in ('Consultar', 'nan'))
                        
                        if tem_taxa:
                            st.markdown("<h3 style='font-size:15px;margin-bottom:10px;'>Condições Gerais</h3>", unsafe_allow_html=True)
                            linhas_taxas = ""
                            if t_adm and t_adm not in ('Consultar', 'nan'):
                                linhas_taxas += row("Taxa de Administração", t_adm, sep=bool(t_perf))
                            if t_perf and t_perf not in ('Consultar', 'nan'):
                                linhas_taxas += row("Taxa de Performance", t_perf, sep=False)
                            st.markdown(linhas_taxas, unsafe_allow_html=True)
                            st.write("") 
                            
                        st.markdown("<h3 style='font-size:15px;margin-bottom:10px;'>Movimentação</h3>", unsafe_allow_html=True)
                        st.markdown(row("Liquidação (Resgate)", f_info['liq'], sep=False), unsafe_allow_html=True)
                        
                        qualificado = "Qualificado" in f_info.get("publico","")
                        bg_pub = "#1A1A1A"
                        cor_pub = "#C5A059" if qualificado else "#FFFFFF"
                        st.markdown(f"<div style='margin-top:12px;background:{bg_pub};border:1px solid #333333;border-radius:4px;padding:8px 14px;font-size:12px;text-align:center;'><span style='color:#A3A3A3;'>Público:</span> <b style='color:{cor_pub};'>{f_info['publico'].upper()}</b></div>", unsafe_allow_html=True)

    else: st.warning("Dados não consolidados. Rode o atualizar_cotas.py")