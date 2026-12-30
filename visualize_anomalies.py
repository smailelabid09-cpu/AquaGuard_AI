
import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "anomaly_detection_results.csv"

st.set_page_config(
    page_title="AquaGuard AI - Anomaly Analysis",
    page_icon="💧",
    layout="wide"
)

st.title("💧 AquaGuard AI")
st.subheader("Analyse intelligente des anomalies de qualité de l'eau")

if not DATA_FILE.exists():
    st.error("Fichier anomaly_detection_results.csv introuvable.")
    st.stop()

df = pd.read_csv(DATA_FILE)
df["DATE_TIME_HEURE"] = pd.to_datetime(df["DATE_TIME_HEURE"])

# Indicateurs
total = len(df)
anomalies = (df["ANOMALY_STATUS"] == "ANOMALY").sum()
normales = total - anomalies
taux = anomalies / total * 100 if total else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Observations", total)
c2.metric("Normales", normales)
c3.metric("Anomalies", anomalies)
c4.metric("Taux d'anomalies", f"{taux:.2f}%")

st.divider()

# Répartition
st.subheader("1. Répartition des observations")

distribution = df["ANOMALY_STATUS"].value_counts().reset_index()
distribution.columns = ["Statut", "Nombre"]

fig = px.pie(
    distribution,
    names="Statut",
    values="Nombre",
    hole=0.45,
    title="Observations normales et anomalies"
)
st.plotly_chart(fig, use_container_width=True)

# Évolution temporelle
st.subheader("2. Évolution temporelle")

daily = (
    df.set_index("DATE_TIME_HEURE")
    .resample("D")["ANOMALY_STATUS"]
    .apply(lambda x: (x == "ANOMALY").sum())
    .reset_index(name="Nombre_anomalies")
)

fig2 = px.line(
    daily,
    x="DATE_TIME_HEURE",
    y="Nombre_anomalies",
    markers=True,
    title="Nombre d'anomalies détectées par jour"
)
st.plotly_chart(fig2, use_container_width=True)

# Paramètres mesurés
features = [
    "PH",
    "CONDUCTANCE SPÉCIFIQUE",
    "TEMPÉRATURE EAU",
    "TURBIDITÉ",
    "OXYGÈNE DISSOUS",
    "OXYGÈNE DISSOUS % SATURATION"
]

available = [col for col in features if col in df.columns]

st.subheader("3. Analyse des paramètres")

parameter = st.selectbox(
    "Choisir un paramètre",
    available
)

fig3 = px.scatter(
    df,
    x="DATE_TIME_HEURE",
    y=parameter,
    color="ANOMALY_STATUS",
    title=f"Évolution de {parameter}",
    hover_data=["ANOMALY_SCORE"]
)
st.plotly_chart(fig3, use_container_width=True)

# Tableau
st.subheader("4. Tableau des anomalies")

anomaly_df = df[df["ANOMALY_STATUS"] == "ANOMALY"]

st.dataframe(
    anomaly_df.sort_values("ANOMALY_SCORE"),
    use_container_width=True
)

st.download_button(
    "Télécharger les anomalies (CSV)",
    anomaly_df.to_csv(index=False).encode("utf-8-sig"),
    file_name="aquaguard_anomalies.csv",
    mime="text/csv"
)
