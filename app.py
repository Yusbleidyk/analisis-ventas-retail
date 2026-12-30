"""
Dashboard interactivo de autoservicio sobre las ventas, construido con
Streamlit. Es el equivalente funcional a un reporte de Power BI: permite
filtrar por pais y rango de fechas sin tocar codigo ni SQL.

Correr con: streamlit run app.py
"""

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dashboard de Ventas - Online Retail", layout="wide")


@st.cache_data
def cargar_datos():
    return pd.read_csv("data/online_retail_clean.csv", parse_dates=["InvoiceDate"])


df = cargar_datos()

st.title(" Dashboard de Ventas - Online Retail (UK, 2010-2011)")
st.caption("Datos reales del dataset 'Online Retail' (UCI Machine Learning Repository)")

# --- Filtros ---
col_filtro1, col_filtro2 = st.columns(2)
with col_filtro1:
    paises = ["Todos"] + sorted(df["Country"].unique().tolist())
    pais_seleccionado = st.selectbox("Pais", paises)

with col_filtro2:
    fecha_min, fecha_max = df["InvoiceDate"].min(), df["InvoiceDate"].max()
    rango_fechas = st.date_input("Rango de fechas", (fecha_min, fecha_max))

df_filtrado = df.copy()
if pais_seleccionado != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Country"] == pais_seleccionado]
if len(rango_fechas) == 2:
    inicio, fin = pd.Timestamp(rango_fechas[0]), pd.Timestamp(rango_fechas[1])
    df_filtrado = df_filtrado[(df_filtrado["InvoiceDate"] >= inicio) & (df_filtrado["InvoiceDate"] <= fin)]

# --- KPIs ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Ingresos totales", f"GBP {df_filtrado['TotalPrice'].sum():,.0f}")
col2.metric("Ordenes", f"{df_filtrado['InvoiceNo'].nunique():,}")
col3.metric("Clientes unicos", f"{df_filtrado['CustomerID'].nunique():,}")
ticket_prom = df_filtrado.groupby("InvoiceNo")["TotalPrice"].sum().mean() if len(df_filtrado) else 0
col4.metric("Ticket promedio", f"GBP {ticket_prom:,.0f}")

st.divider()

# --- Graficos ---
col_izq, col_der = st.columns(2)

with col_izq:
    st.subheader("Ingresos por mes")
    mensual = df_filtrado.set_index("InvoiceDate").resample("ME")["TotalPrice"].sum()
    st.line_chart(mensual)

with col_der:
    st.subheader("Top 10 productos por ingresos")
    top_productos = df_filtrado.groupby("Description")["TotalPrice"].sum().sort_values(ascending=False).head(10)
    st.bar_chart(top_productos)

st.subheader("Ingresos por pais")
ingresos_pais = df_filtrado.groupby("Country")["TotalPrice"].sum().sort_values(ascending=False).head(10)
st.bar_chart(ingresos_pais)

st.subheader("Detalle de transacciones filtradas")
st.dataframe(df_filtrado.head(200))
