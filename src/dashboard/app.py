"""
Dashboard de GestorIA — Streamlit
Ejecutar: streamlit run src/dashboard/app.py
"""
import streamlit as st
import pandas as pd
from src.models.sheets import obtener_registros

st.set_page_config(page_title="GestorIA Dashboard", page_icon="🧠", layout="wide")
st.title("🧠 GestorIA — Dashboard Personal")

@st.cache_data(ttl=60)
def cargar_datos():
    registros = obtener_registros()
    if not registros:
        return pd.DataFrame()
    df = pd.DataFrame(registros)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df

df = cargar_datos()

if df.empty:
    st.warning("No hay registros aún. Empieza enviando mensajes al bot de Telegram.")
    st.stop()

# ── KPIs ──────────────────────────────────────────────────────
st.subheader("Resumen del período")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total registros", len(df))
col2.metric("Tareas",  len(df[df["categoria"] == "TAREA"]))
col3.metric("Notas",   len(df[df["categoria"] == "NOTA"]))
gastos = df[df["categoria"] == "GASTO"]
col4.metric("Registros financieros", len(gastos))

# ── Timeline ──────────────────────────────────────────────────
st.subheader("Actividad por día")
actividad = df.groupby([df["timestamp"].dt.date, "categoria"]).size().unstack(fill_value=0)
st.bar_chart(actividad)

# ── Finanzas ──────────────────────────────────────────────────
st.subheader("Balance financiero")
import json as _json

def extraer_monto(row):
    try:
        d = _json.loads(row["dato_extraido_json"])
        return float(d.get("monto", 0))
    except Exception:
        return 0.0

fin = df[df["categoria"].isin(["GASTO", "INGRESO"])].copy()
if not fin.empty:
    fin["monto"] = fin.apply(extraer_monto, axis=1)
    resumen = fin.groupby("categoria")["monto"].sum()
    st.bar_chart(resumen)
    balance = resumen.get("INGRESO", 0) - resumen.get("GASTO", 0)
    st.metric("Balance neto", f"${balance:,.0f} COP",
              delta_color="normal" if balance >= 0 else "inverse")

# ── Buscador ──────────────────────────────────────────────────
st.subheader("Buscar en historial")
query = st.text_input("Palabra clave")
if query:
    mask = df["mensaje_original"].str.contains(query, case=False, na=False)
    resultado = df[mask][["timestamp", "categoria", "mensaje_original"]]
    st.dataframe(resultado, use_container_width=True)
