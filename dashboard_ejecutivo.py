import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
import base64

# ==============================================================================
# 1. LOGOTIPO MINIATURA (SOLO ÍCONO PARA PÁGINA Y ENCABEZADO)
# ==============================================================================
LOGO_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32">
  <rect width="32" height="32" rx="7" fill="#5B21B6"/>
  <path d="M7 21h12l4-6h2v6h-2" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linejoin="round"/>
  <circle cx="11" cy="22.5" r="2.2" fill="#EDE9FE"/>
  <circle cx="21" cy="22.5" r="2.2" fill="#EDE9FE"/>
  <path d="M9 11h9" stroke="#DDD6FE" stroke-width="2.2" stroke-linecap="round"/>
</svg>
""".strip()
LOGO_DATA_URI = "data:image/svg+xml;base64," + base64.b64encode(LOGO_SVG.encode("utf-8")).decode("utf-8")

st.set_page_config(
    page_title="Dashboard Ejecutivo",
    page_icon=LOGO_DATA_URI,
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# 2. ESTILOS MORADO & BLANCO (TARJETAS KPI SOMBREADAS)
# ==============================================================================
st.markdown("""
<style>
    .stApp {
        background-color: #FAF8FF;
        color: #1E1035;
    }
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E9D5FF;
    }
    .icon-topbar {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 0.7rem 1.1rem;
        background: #FFFFFF;
        border: 1px solid #E9D5FF;
        border-left: 4px solid #6D28D9;
        border-radius: 12px;
        margin-bottom: 1.1rem;
        box-shadow: 0 4px 16px rgba(91, 33, 182, 0.08);
    }
    .icon-topbar img {
        width: 24px;
        height: 24px;
        border-radius: 6px;
        flex-shrink: 0;
    }
    .icon-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #2E1065;
        margin: 0;
        line-height: 1.2;
    }
    .icon-sub {
        font-size: 0.8rem;
        color: #6B21A8;
        margin: 0;
    }
    .kpi-card {
        background: #FFFFFF;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        box-shadow: 0 6px 20px rgba(76, 29, 149, 0.09);
        border: 1px solid #EDE9FE;
        border-top: 3px solid #7C3AED;
        height: 100%;
    }
    .kpi-card.accent-deep  { border-top-color: #4C1D95; }
    .kpi-card.accent-soft  { border-top-color: #9333EA; }
    .kpi-card.accent-alert { border-top-color: #BE123C; }
    .kpi-card.accent-warn  { border-top-color: #C026D3; }

    .kpi-title {
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        color: #6D28D9;
        letter-spacing: 0.5px;
        margin-bottom: 0.3rem;
    }
    .kpi-value {
        font-size: 1.48rem;
        font-weight: 800;
        color: #1E1035;
        line-height: 1.15;
        margin-bottom: 0.35rem;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #5B4B75;
    }
    .badge-ok {
        background: #F3E8FF;
        color: #5B21B6;
        padding: 1px 7px;
        border-radius: 5px;
        font-weight: 700;
        border: 1px solid #D8B4FE;
    }
    .badge-alert {
        background: #FFE4E6;
        color: #9F1239;
        padding: 1px 7px;
        border-radius: 5px;
        font-weight: 700;
        border: 1px solid #FECDD3;
    }
    .badge-warn {
        background: #FAE8FF;
        color: #86198F;
        padding: 1px 7px;
        border-radius: 5px;
        font-weight: 700;
        border: 1px solid #F5D0FE;
    }
</style>
""", unsafe_allow_html=True)

PLOT_BG = "#FFFFFF"
PURPLE_SEQ = ["#6D28D9", "#9333EA", "#4C1D95", "#C084FC", "#A855F7"]

# ==============================================================================
# 3. INGESTA Y HOMOLOGACIÓN
# ==============================================================================
ROUTE_HOMOLOGATION = {
    'TOLUCA-TIZAYUCA': ('NANDOG', 'TIZAYUCA'),
    'TOLUCA-WM CUAUTITLAN': ('NANDOG', 'CUAUTITLAN'),
    'TOLUCA-WM CHALCO': ('NANDOG', 'CHALCO'),
    'TOLUCA-SANTA BARBARA': ('NANDOG', 'SANTA BARBARA'),
    'TOLUCA-MTY': ('NANDOG', 'MONTERREY'),
    'TOLUCA-GDA': ('NANDOG', 'GUADALAJARA'),
    'TOLUCA-ZUMPANGO': ('NANDOG', 'ZUMPANGO'),
    'TOLUCA-MERIDA': ('NANDOG', 'MERIDA'),
    'TOLUCA-VILLAHERMOSA': ('NANDOG', 'VILLAHERMOSA'),
    'TOLUCA-CULIACAN': ('NANDOG', 'CULIACAN'),
    'TOLUCA-CHIHUAHUA': ('NANDOG', 'CHIHUAHUA'),
    'TOLUCA-TIJUANA': ('NANDOG', 'TIJUANA'),
    'TOLUCA-MEXICALI': ('NANDOG', 'MEXICALI'),
    'TOLUCA- JILOTEPEC': ('NANDOG', 'JILOTEPEC'),
    'TOLUCA-TULTITLAN': ('NANDOG', 'TULTITLAN'),
    'TOLUCA - TOLUCA': ('NANDOG', 'TOLUCA'),
    'TOLUCA-IZTAPALAPA': ('NANDOG', 'IZTAPALAPA'),
    'TIZAYUCA- ZUMPANGO': ('HCK', 'ZUMPANGO'),
    'TOLUCA-TLAXCALA': ('NANDOG', 'TLAXCALA'),
    'TOLUCA-SILAO': ('NANDOG', 'SILAO'),
    'CUAUTITLAN - ZUMPANGO': ('CUAUTITLAN', 'ZUMPANGO')
}


@st.cache_data(show_spinner=False)
def cargar_y_procesar_datos(file_cargas, file_tarifas):
    df = pd.read_excel(file_cargas, sheet_name='CARGAS', header=1)
    df.columns = [str(c).strip() for c in df.columns]

    str_cols = [
        'Configuracion', 'Estatus', 'Tipo de carga', 'Clasificacion de Cliente',
        'Origen de Carga', 'Direccion de Entrega', 'TIPO DE UNIDAD',
        'LINEA DE TRANSPORTE', 'Placas', 'Factura', 'Sinube',
        'Observaciones', 'QUIEN REALIZA LA MANIOBRA'
    ]
    for col in str_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().replace({'nan': np.nan, 'None': np.nan, '': np.nan})

    for col in ['Tarimas', 'Cajas x Entregar', 'Peso', 'Valor ODC', 'Valor Flete', 'PAGO MANIOBRA']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    df['Fecha de Carga'] = pd.to_datetime(df['Fecha de Carga'], errors='coerce')
    df['Mes_Nombre'] = df['Fecha de Carga'].dt.strftime('%Y-%m').fillna('Sin Fecha')

    df['Posible_Duplicado'] = False
    mask_valid_dup = df['Placas'].notna() & df['Fecha de Carga'].notna() & (df['Valor Flete'] > 0)
    dup_idx = df[mask_valid_dup].duplicated(
        subset=['Fecha de Carga', 'Placas', 'Origen de Carga', 'Direccion de Entrega', 'Tipo de carga', 'Valor Flete'],
        keep='first'
    )
    df.loc[dup_idx[dup_idx].index, 'Posible_Duplicado'] = True

    tar_raw = pd.read_excel(file_tarifas, sheet_name='Hoja1', header=None)
    ext_records = []
    for idx in range(4, min(26, len(tar_raw))):
        r = tar_raw.iloc[idx]
        ruta_raw = str(r[1]).strip()
        if ruta_raw in ROUTE_HOMOLOGATION:
            orig, dest = ROUTE_HOMOLOGATION[ruta_raw]
            unit_cols = {
                'TRAILER': pd.to_numeric(r[2], errors='coerce'),
                'TORTON': pd.to_numeric(r[3], errors='coerce'),
                'CAMIONETA 3.5': pd.to_numeric(r[4], errors='coerce'),
                'CAMIONETA 1.5': pd.to_numeric(r[5], errors='coerce'),
            }
            tarifa_cm_trailer = pd.to_numeric(r[6], errors='coerce')
            for unit, val in unit_cols.items():
                if pd.notna(val):
                    ext_records.append({
                        'Origen_norm': orig,
                        'Destino_norm': dest,
                        'TIPO DE UNIDAD': unit,
                        'Ruta_Tarifario': ruta_raw,
                        'Tarifa_Estandar': val,
                        'Tarifa_CM': tarifa_cm_trailer if unit == 'TRAILER' else np.nan
                    })
    df_tar_ext = pd.DataFrame(ext_records)

    df = df.merge(
        df_tar_ext,
        left_on=['Origen de Carga', 'Direccion de Entrega', 'TIPO DE UNIDAD'],
        right_on=['Origen_norm', 'Destino_norm', 'TIPO DE UNIDAD'],
        how='left'
    )
    df['Var_vs_Estandar'] = np.where(
        df['Valor Flete'].notna() & df['Tarifa_Estandar'].notna(),
        df['Valor Flete'] - df['Tarifa_Estandar'],
        np.nan
    )
    df['Var_vs_CM'] = np.where(
        df['Valor Flete'].notna() & df['Tarifa_CM'].notna(),
        df['Valor Flete'] - df['Tarifa_CM'],
        np.nan
    )
    return df, df_tar_ext


def render_kpi_card(title, value, sub_html, accent_class=""):
    st.markdown(f"""
    <div class="kpi-card {accent_class}">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{sub_html}</div>
    </div>
    """, unsafe_allow_html=True)


def convertir_excel_descarga(df_export):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_export.to_excel(writer, index=False, sheet_name='Auditoria_2026')
    return output.getvalue()


# ==============================================================================
# 4. BARRA LATERAL (SOLO ÍCONO)
# ==============================================================================
with st.sidebar:
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:8px;"><img src="{LOGO_DATA_URI}" width="20" height="20"/><b>Filtros · 2026</b></div>',
        unsafe_allow_html=True
    )
    st.divider()

    up_cargas = st.file_uploader("CARGAS 2026 (.xlsx)", type=['xlsx'])
    up_tarifas = st.file_uploader("Tarifario ControlMatch (.xlsx)", type=['xlsx'])

    cargas_src = up_cargas if up_cargas is not None else "CARGAS 2026.xlsx"
    tarifas_src = up_tarifas if up_tarifas is not None else "TRANSPORTES TARIFAS 2026-EFICIENCIA2-CONTROLMATCH.xlsx"

    try:
        df_raw, _ = cargar_y_procesar_datos(cargas_src, tarifas_src)
        datos_cargados = True
    except Exception as e:
        datos_cargados = False
        st.error(f"Error al cargar archivos: {e}")

    if datos_cargados:
        st.divider()
        excluir_duplicados = st.toggle("Depurar fletes duplicados por ODC", value=False)
        sel_estatus = st.multiselect("Estatus", sorted(df_raw['Estatus'].dropna().unique()), default=sorted(df_raw['Estatus'].dropna().unique()))
        sel_origen = st.multiselect("Origen", sorted(df_raw['Origen de Carga'].dropna().unique()), default=sorted(df_raw['Origen de Carga'].dropna().unique()))
        sel_unidad = st.multiselect("Unidad", sorted(df_raw['TIPO DE UNIDAD'].dropna().unique()), default=sorted(df_raw['TIPO DE UNIDAD'].dropna().unique()))
        meses_opts = sorted([m for m in df_raw['Mes_Nombre'].unique() if m != 'Sin Fecha'])
        sel_meses = st.multiselect("Mes", meses_opts, default=meses_opts)

# ==============================================================================
# 5. ENCABEZADO (SOLO ÍCONO)
# ==============================================================================
st.markdown(f"""
<div class="icon-topbar">
    <img src="{LOGO_DATA_URI}" alt="Icono"/>
    <div>
        <div class="icon-title">Dashboard Ejecutivo de Transporte</div>
        <div class="icon-sub">Auditoría de fletes 2026 vs. Tarifario Estándar y Tarifa CM</div>
    </div>
</div>
""", unsafe_allow_html=True)

if not datos_cargados:
    st.stop()

df = df_raw.copy()
if sel_estatus:
    df = df[df['Estatus'].isin(sel_estatus)]
if sel_origen:
    df = df[df['Origen de Carga'].isin(sel_origen)]
if sel_unidad:
    df = df[df['TIPO DE UNIDAD'].isin(sel_unidad)]
if sel_meses:
    df = df[df['Mes_Nombre'].isin(sel_meses) | (df['Mes_Nombre'] == 'Sin Fecha')]

df['Flete_Analizado'] = np.where(excluir_duplicados & df['Posible_Duplicado'], 0.0, df['Valor Flete'].fillna(0.0))
df['Var_Estandar_Analizada'] = np.where(excluir_duplicados & df['Posible_Duplicado'], np.nan, df['Var_vs_Estandar'])
df['Var_CM_Analizada'] = np.where(excluir_duplicados & df['Posible_Duplicado'], np.nan, df['Var_vs_CM'])

# ==============================================================================
# 6. KPIS EN CUADROS SOMBREADOS
# ==============================================================================
flete_total = df['Flete_Analizado'].sum()
maniobra_total = df['PAGO MANIOBRA'].fillna(0).sum()
costo_total = flete_total + maniobra_total
valor_odc = df['Valor ODC'].fillna(0).sum()
pct_flete_odc = (flete_total / valor_odc * 100) if valor_odc > 0 else 0.0
tarimas_total = df['Tarimas'].fillna(0).sum()
costo_tarima = (flete_total / tarimas_total) if tarimas_total > 0 else 0.0
var_est = df['Var_Estandar_Analizada'].sum()
var_cm = df['Var_CM_Analizada'].sum()
tasa_cierre = ((df['Estatus'] == 'CONCLUIDO').sum() / len(df) * 100) if len(df) > 0 else 0.0
monto_dup = df.loc[df['Posible_Duplicado'], 'Valor Flete'].sum()
conteo_dup = int(df['Posible_Duplicado'].sum())

r1 = st.columns(4)
with r1[0]:
    render_kpi_card("Gasto Total Flete", f"${flete_total:,.0f}", f"{(df['Flete_Analizado']>0).sum():,} cargas costeadas", "accent-deep")
with r1[1]:
    render_kpi_card("Costo Logístico Total", f"${costo_total:,.0f}", f"Maniobras: <b>${maniobra_total:,.0f}</b>", "accent-soft")
with r1[2]:
    render_kpi_card("% Flete vs. ODC", f"{pct_flete_odc:.2f}%", f"ODC: <b>${valor_odc/1e6:,.2f}M</b>")
with r1[3]:
    render_kpi_card("Costo / Tarima", f"${costo_tarima:,.2f}", f"<b>{tarimas_total:,.0f}</b> tarimas")

st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

r2 = st.columns(4)
with r2[0]:
    b_est = f"<span class='badge-ok'>Ahorro ${abs(var_est):,.0f}</span>" if var_est <= 0 else f"<span class='badge-alert'>+${var_est:,.0f}</span>"
    render_kpi_card("Vs. Tarifario Estándar", f"${var_est:+,.0f}", b_est, "accent-deep" if var_est <= 0 else "accent-alert")
with r2[1]:
    b_cm = f"<span class='badge-ok'>Ahorro ${abs(var_cm):,.0f}</span>" if var_cm <= 0 else f"<span class='badge-alert'>+${var_cm:,.0f}</span>"
    render_kpi_card("Vs. Tarifa CM (Tráiler)", f"${var_cm:+,.0f}", b_cm, "accent-deep" if var_cm <= 0 else "accent-alert")
with r2[2]:
    render_kpi_card("Tasa de Cierre", f"{tasa_cierre:.1f}%", f"Rechazos: <b>{(df['Estatus']=='RECHAZADO').sum()}</b>")
with r2[3]:
    render_kpi_card("Fletes Duplicados", f"${monto_dup:,.0f}", f"<span class='badge-warn'>{conteo_dup} filas</span>", "accent-warn")

st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

# ==============================================================================
# 7. GRÁFICOS (TEMA MORADO Y BLANCO)
# ==============================================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "Evolución Mensual",
    "Auditoría vs. Tarifario",
    "Transportistas",
    "Duplicados y Subutilización"
])

with tab1:
    c_l, c_r = st.columns([1.6, 1])
    df_mes = df[df['Mes_Nombre'] != 'Sin Fecha'].groupby('Mes_Nombre', as_index=False).agg(
        Flete=('Flete_Analizado', 'sum'),
        Maniobra=('PAGO MANIOBRA', 'sum'),
        Tarimas=('Tarimas', 'sum')
    ).sort_values('Mes_Nombre')

    fig_mes = go.Figure()
    fig_mes.add_trace(go.Bar(x=df_mes['Mes_Nombre'], y=df_mes['Flete'], name='Flete', marker_color='#6D28D9'))
    fig_mes.add_trace(go.Bar(x=df_mes['Mes_Nombre'], y=df_mes['Maniobra'], name='Maniobras', marker_color='#C084FC'))
    fig_mes.add_trace(go.Scatter(x=df_mes['Mes_Nombre'], y=df_mes['Tarimas'], name='Tarimas', yaxis='y2', mode='lines+markers', line=dict(color='#3B0764', width=2.5)))
    fig_mes.update_layout(
        barmode='stack',
        paper_bgcolor=PLOT_BG, plot_bgcolor=PLOT_BG,
        font=dict(color='#2E1065'),
        yaxis=dict(title="MXN", gridcolor='#F3E8FF'),
        yaxis2=dict(title="Tarimas", overlaying='y', side='right', showgrid=False),
        height=400, margin=dict(l=15, r=15, t=30, b=15)
    )
    c_l.plotly_chart(fig_mes, use_container_width=True)

    df_u = df.groupby('TIPO DE UNIDAD', dropna=False, as_index=False)['Flete_Analizado'].sum()
    df_u['TIPO DE UNIDAD'] = df_u['TIPO DE UNIDAD'].fillna('SIN ESPECIFICAR')
    fig_u = px.pie(df_u, values='Flete_Analizado', names='TIPO DE UNIDAD', hole=0.55, color_discrete_sequence=PURPLE_SEQ)
    fig_u.update_layout(paper_bgcolor=PLOT_BG, font=dict(color='#2E1065'), height=400, margin=dict(l=10, r=10, t=30, b=10))
    c_r.plotly_chart(fig_u, use_container_width=True)

with tab2:
    ref = st.radio("Referencia:", ["Tarifario Estándar", "Tarifa CM (Tráiler)"], horizontal=True)
    col_v = 'Var_Estandar_Analizada' if "Estándar" in ref else 'Var_CM_Analizada'
    df_r = df[df[col_v].notna()].groupby(['Ruta_Tarifario', 'TIPO DE UNIDAD'], as_index=False).agg(
        Viajes=('Flete_Analizado', 'count'),
        Desviacion=(col_v, 'sum')
    ).sort_values('Desviacion')
    df_r['Ruta'] = df_r['Ruta_Tarifario'] + " (" + df_r['TIPO DE UNIDAD'] + ")"
    df_r['Tipo'] = np.where(df_r['Desviacion'] > 0, 'Sobrecosto', 'Ahorro')
    fig_r = px.bar(
        df_r, x='Desviacion', y='Ruta', color='Tipo', orientation='h',
        color_discrete_map={'Sobrecosto': '#BE123C', 'Ahorro': '#7C3AED'}
    )
    fig_r.update_layout(paper_bgcolor=PLOT_BG, plot_bgcolor=PLOT_BG, font=dict(color='#2E1065'), height=500, xaxis=dict(gridcolor='#F3E8FF'))
    st.plotly_chart(fig_r, use_container_width=True)

with tab3:
    df_c = df[df['LINEA DE TRANSPORTE'].notna()].groupby('LINEA DE TRANSPORTE', as_index=False).agg(
        Flete=('Flete_Analizado', 'sum'),
        Maniobras=('PAGO MANIOBRA', 'sum'),
        Tarimas=('Tarimas', 'sum')
    ).sort_values('Flete', ascending=False)
    fig_c = px.bar(
        df_c.head(12).sort_values('Flete'), x='Flete', y='LINEA DE TRANSPORTE', orientation='h',
        color='Flete', color_continuous_scale=['#EDE9FE', '#7C3AED', '#3B0764']
    )
    fig_c.update_layout(paper_bgcolor=PLOT_BG, plot_bgcolor=PLOT_BG, font=dict(color='#2E1065'), height=440, xaxis=dict(gridcolor='#F3E8FF'))
    st.plotly_chart(fig_c, use_container_width=True)
    st.dataframe(df_c, use_container_width=True, hide_index=True)

with tab4:
    c1, c2 = st.columns(2)
    with c1:
        st.caption("Posibles fletes duplicados")
        st.dataframe(
            df[df['Posible_Duplicado']][['Fecha de Carga', 'LINEA DE TRANSPORTE', 'Placas', 'Direccion de Entrega', 'Valor Flete']],
            use_container_width=True, hide_index=True
        )
    with c2:
        st.caption("Tráilers < 10 tarimas")
        st.dataframe(
            df[(df['TIPO DE UNIDAD']=='TRAILER') & (df['Tarimas']>0) & (df['Tarimas']<10)][['Fecha de Carga', 'LINEA DE TRANSPORTE', 'Direccion de Entrega', 'Tarimas', 'Valor Flete']],
            use_container_width=True, hide_index=True
        )
    st.download_button("Exportar Excel Auditado", convertir_excel_descarga(df), "Auditoria_2026.xlsx")