import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Observatorio NiNi - Pasto",
    page_icon="📊",
    layout="wide"
)

@st.cache_data
def cargar_datos():
    try:
        return pd.read_csv("datos_nini_pasto.csv")
    except:
        st.error("No se encontró el archivo datos_nini_pasto.csv")
        return None

df = cargar_datos()
if df is None:
    st.stop()

st.sidebar.title("Filtros")
anios = sorted(df['ANIO'].unique())
anio_sel = st.sidebar.multiselect("Año", anios, default=anios)

df_f = df[df['ANIO'].isin(anio_sel)].copy()

st.title("📊 Observatorio NiNi - Pasto (2020-2024)")

col1, col2, col3 = st.columns(3)
col1.metric("Total jóvenes", f"{len(df_f):,}")
col2.metric("Prevalencia NiNi", f"{df_f['NINI'].mean():.1%}")
col3.metric("Mujeres NiNi", f"{df_f[df_f['MUJER']==1]['NINI'].mean():.1%}")

tab1, tab2, tab3, tab4 = st.tabs(["Dashboard", "Modelos", "Simulador", "Agentes IA"])

with tab1:
    st.header("Dashboard de Prevalencia")
    prev_anio = df_f.groupby('ANIO')['NINI'].mean().reset_index()
    fig = px.bar(prev_anio, x='ANIO', y='NINI', title="Prevalencia por Año")
    fig.update_layout(yaxis_tickformat='.0%')
    st.plotly_chart(fig, use_container_width=True)

    df_f['GRUPO_EDAD'] = pd.cut(df_f['EDAD'], bins=[13,17,21,24,28],
                                labels=['14-17','18-21','22-24','25-28'])
    prev_edad = df_f.groupby('GRUPO_EDAD', observed=True)['NINI'].mean().reset_index()
    fig2 = px.bar(prev_edad, x='GRUPO_EDAD', y='NINI', title="Prevalencia por Edad")
    fig2.update_layout(yaxis_tickformat='.0%')
    st.plotly_chart(fig2, use_container_width=True)

with tab2:
    st.header("Comparación de Modelos")
    efectos = pd.DataFrame({
        'Variable': ['Nivel Bajo', 'Nivel Alto', 'Año 2021', 'Mujer', 'Edad', 'Casado', 'Niños en hogar'],
        'LPM (pp)': [36.5, 1.2, 8.8, 2.8, 3.0, 14.2, 9.5],
        'Logit (pp)': [38.2, 1.6, 9.5, 2.5, 3.1, 13.9, 9.7],
        'Probit (pp)': [36.8, 2.0, 9.2, 2.4, 3.1, 13.8, 9.8]
    })
    st.dataframe(efectos, use_container_width=True)

with tab3:
    st.header("Simulador de Política")
    edad = st.slider("Edad", 14, 28, 22)
    mujer = st.checkbox("Es mujer", value=True)
    casado = st.checkbox("Casado o en unión libre")
    ninos = st.checkbox("Niños en el hogar (0-5 años)")
    nivel = st.selectbox("Nivel educativo", ["Bajo", "Medio", "Alto"], index=1)

    prob = 0.35
    if nivel == "Bajo":
        prob += 0.38
    elif nivel == "Alto":
        prob += 0.02
    if mujer:
        prob += 0.025
    if casado:
        prob += 0.14
    if ninos:
        prob += 0.10
    prob += (edad - 21) * 0.031
    prob = max(0.05, min(0.95, prob))

    st.metric("Probabilidad estimada de ser NiNi", f"{prob:.1%}")
    st.progress(prob)

with tab4:
    st.header("Agentes de IA")
    agente = st.selectbox("Selecciona un agente", [
        "Política Educativa",
        "Género y Cuidado",
        "Recomendaciones de Política"
    ])
    if st.button("Consultar agente"):
        if agente == "Política Educativa":
            st.write("El nivel educativo bajo aumenta la probabilidad de ser NiNi en aproximadamente 38 puntos porcentuales. Se recomienda fortalecer la retención escolar y la culminación de la educación media.")
        elif agente == "Género y Cuidado":
            st.write("Parte importante de la brecha de género se explica por el estado civil y la presencia de niños pequeños en el hogar (responsabilidades de cuidado).")
        else:
            st.write("Recomendaciones: mejorar retención educativa, implementar políticas de cuidado y revisar la pertinencia de la formación técnica en Pasto.")

st.caption("Observatorio NiNi - Cabecera Municipal de Pasto | Datos: GEIH-DANE 2020-2024")
