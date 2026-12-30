
import os
import smtplib
from io import BytesIO
from pathlib import Path
from email.message import EmailMessage

import streamlit as st
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

import folium
from streamlit_folium import st_folium

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

# =========================================================
# CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "water_quality_classified.csv"
ALERT_FILE = BASE_DIR / "environmental_alerts.csv"
COORD_FILE = BASE_DIR / "stations_coordinates.csv"

PARAMETERS = [
    "PH",
    "CONDUCTANCE SPÉCIFIQUE",
    "TEMPÉRATURE EAU",
    "TURBIDITÉ",
    "OXYGÈNE DISSOUS",
    "OXYGÈNE DISSOUS % SATURATION"
]

PARAMETER_LABELS = {
    "PH": "pH",
    "CONDUCTANCE SPÉCIFIQUE": "Conductivité spécifique",
    "TEMPÉRATURE EAU": "Température de l'eau",
    "TURBIDITÉ": "Turbidité",
    "OXYGÈNE DISSOUS": "Oxygène dissous",
    "OXYGÈNE DISSOUS % SATURATION": "Saturation en oxygène"
}

COLORS = {
    "STABLE": "#16A34A",
    "VIGILANCE": "#E9A23B",
    "ALERTE": "#DC2626",
    "CRITIQUE": "#DC2626",
    "ANOMALIE IA": "#7C3AED",
    "NORMAL": "#16A34A",
    "ANOMALY": "#DC2626"
}

st.set_page_config(
    page_title="AquaGuard AI V2",
    page_icon="💧",
    layout="wide"
)

# =========================================================
# STYLE
# =========================================================

st.markdown("""
<style>
.stApp {
    background-color: #F4F7FB;
}
.block-container {
    padding-top: 1.5rem;
}
[data-testid="stMetric"] {
    background: white;
    padding: 15px;
    border: 1px solid #E4EAF1;
    border-radius: 12px;
}
h1, h2, h3 {
    color: #163A59;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# DATA LOADING
# =========================================================

@st.cache_data(ttl=30)
def load_data():

    if not DATA_FILE.exists():
        raise FileNotFoundError(DATA_FILE)

    if not ALERT_FILE.exists():
        raise FileNotFoundError(ALERT_FILE)

    data = pd.read_csv(DATA_FILE, encoding="utf-8-sig")
    alerts = pd.read_csv(ALERT_FILE, encoding="utf-8-sig")

    data["DATE_TIME_HEURE"] = pd.to_datetime(
        data["DATE_TIME_HEURE"], errors="coerce"
    )

    alerts["DATE_DEBUT"] = pd.to_datetime(
        alerts["DATE_DEBUT"], errors="coerce"
    )

    alerts["DATE_FIN"] = pd.to_datetime(
        alerts["DATE_FIN"], errors="coerce"
    )

    for col in PARAMETERS:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    return data, alerts


try:
    df, alerts = load_data()
except Exception as error:
    st.error(f"Erreur de chargement des données : {error}")
    st.stop()

# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.markdown("# 💧 AquaGuard AI")
st.sidebar.caption("Environmental Intelligence Platform")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Live Monitoring",
        "Station Map",
        "Water Quality",
        "AI Detection",
        "Multivariate Analysis",
        "Alert Center",
        "PDF Reports",
        "Data Explorer"
    ]
)

st.sidebar.divider()

auto_refresh = st.sidebar.toggle(
    "Actualisation automatique",
    value=False
)

refresh_seconds = st.sidebar.selectbox(
    "Fréquence d'actualisation",
    [15, 30, 60, 120],
    index=1
)

if auto_refresh:
    st_autorefresh(
        interval=refresh_seconds * 1000,
        key="aquaguard_refresh"
    )

if st.sidebar.button("Actualiser maintenant", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

st.sidebar.caption(
    f"Dernière ouverture : {pd.Timestamp.now().strftime('%d/%m/%Y %H:%M:%S')}"
)

# =========================================================
# COMMON DATA
# =========================================================

df = df.dropna(subset=["DATE_TIME_HEURE"]).copy()

if df.empty:
    st.error("Aucune observation avec date valide.")
    st.stop()

latest_date = df["DATE_TIME_HEURE"].max()
latest_row = df.sort_values("DATE_TIME_HEURE").iloc[-1]

stations = df["STATION_NO"].dropna().unique().tolist()

selected_station = st.sidebar.selectbox(
    "Station",
    ["Toutes les stations"] + stations
)

if selected_station != "Toutes les stations":
    data = df[df["STATION_NO"] == selected_station].copy()
else:
    data = df.copy()

if data.empty:
    st.warning("Aucune donnée pour cette station.")
    st.stop()

st.sidebar.caption(f"{len(data):,} observations")

# =========================================================
# HEADER
# =========================================================

st.title("💧 AquaGuard AI V2")
st.caption(
    "Plateforme intelligente de surveillance et d'analyse "
    "de la qualité des eaux."
)

st.divider()

# =========================================================
# OVERVIEW
# =========================================================

if page == "Overview":

    st.subheader("Vue générale")

    total = len(data)

    stable = (
        data["NIVEAU_VIGILANCE"].eq("STABLE").sum()
        if "NIVEAU_VIGILANCE" in data else 0
    )

    vigilance = (
        data["NIVEAU_VIGILANCE"].eq("VIGILANCE").sum()
        if "NIVEAU_VIGILANCE" in data else 0
    )

    critical = (
        data["NIVEAU_VIGILANCE"].eq("ALERTE").sum()
        if "NIVEAU_VIGILANCE" in data else 0
    )

    anomaly_count = (
        data["ANOMALY_STATUS"].eq("ANOMALY").sum()
        if "ANOMALY_STATUS" in data else 0
    )

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Observations", f"{total:,}")
    c2.metric("Stables", f"{stable:,}")
    c3.metric("Vigilance", f"{vigilance:,}")
    c4.metric("Alertes qualité", f"{critical:,}")
    c5.metric("Anomalies IA", f"{anomaly_count:,}")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.markdown("#### Classification de la qualité")

        if "NIVEAU_VIGILANCE" in data:
            counts = data["NIVEAU_VIGILANCE"].value_counts().reset_index()
            counts.columns = ["Niveau", "Nombre"]

            fig = px.pie(
                counts,
                names="Niveau",
                values="Nombre",
                hole=0.55,
                color="Niveau",
                color_discrete_map=COLORS
            )
            st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("#### Détection IA")

        if "ANOMALY_STATUS" in data:
            counts = data["ANOMALY_STATUS"].value_counts().reset_index()
            counts.columns = ["Statut", "Nombre"]

            fig = px.bar(
                counts,
                x="Statut",
                y="Nombre",
                color="Statut",
                color_discrete_map=COLORS
            )
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Évolution de la turbidité")

    fig = px.line(
        data.sort_values("DATE_TIME_HEURE"),
        x="DATE_TIME_HEURE",
        y="TURBIDITÉ",
        color="NIVEAU_VIGILANCE",
        color_discrete_map=COLORS
    )

    fig.add_hline(
        y=50,
        line_dash="dash",
        annotation_text="Seuil critique provisoire"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Dernières mesures")

    st.dataframe(
        data.sort_values("DATE_TIME_HEURE", ascending=False).head(20),
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# LIVE MONITORING
# =========================================================

elif page == "Live Monitoring":

    st.subheader("Surveillance des dernières observations")

    st.info(
        "L'actualisation recharge les fichiers locaux. "
        "Elle ne collecte pas automatiquement de nouvelles mesures "
        "depuis une station physique."
    )

    latest = data.sort_values("DATE_TIME_HEURE").iloc[-1]

    st.metric(
        "Dernière mesure enregistrée",
        latest["DATE_TIME_HEURE"].strftime("%d/%m/%Y %H:%M")
    )

    cols = st.columns(3)

    for i, parameter in enumerate(PARAMETERS):
        value = latest.get(parameter, np.nan)

        if pd.notna(value):
            cols[i % 3].metric(
                PARAMETER_LABELS[parameter],
                f"{value:.2f}"
            )

    st.markdown("#### État de la dernière observation")

    status = latest.get("NIVEAU_VIGILANCE", "Non disponible")
    ai_status = latest.get("ANOMALY_STATUS", "Non disponible")

    st.write("Classification :", status)
    st.write("Détection IA :", ai_status)

    if status == "ALERTE" or ai_status == "ANOMALY":
        st.error("Une situation nécessitant une vérification a été détectée.")
    elif status == "VIGILANCE":
        st.warning("Une vigilance est recommandée.")
    else:
        st.success("Aucune alerte sur la dernière observation.")

    st.markdown("#### Historique récent")

    st.dataframe(
        data.sort_values("DATE_TIME_HEURE", ascending=False).head(50),
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# STATION MAP
# =========================================================

elif page == "Station Map":

    st.subheader("Cartographie des stations de mesure")

    if not COORD_FILE.exists():

        st.warning(
            "Les coordonnées GPS ne sont pas encore disponibles."
        )

        st.write(
            "Crée un fichier stations_coordinates.csv avec les colonnes :"
        )

        st.code(
            "STATION_NO,LATITUDE,LONGITUDE\n"
            "MA05OC0001,latitude_reelle,longitude_reelle",
            language="csv"
        )

        st.info(
            "Remplace les deux valeurs par les coordonnées vérifiées "
            "de la station. Ne conserve pas les mots latitude_reelle "
            "et longitude_reelle."
        )

    else:

        coords = pd.read_csv(COORD_FILE, encoding="utf-8-sig")

        required = {"STATION_NO", "LATITUDE", "LONGITUDE"}

        if not required.issubset(coords.columns):
            st.error("Colonnes GPS manquantes dans le fichier.")
        else:

            coords["LATITUDE"] = pd.to_numeric(
                coords["LATITUDE"], errors="coerce"
            )
            coords["LONGITUDE"] = pd.to_numeric(
                coords["LONGITUDE"], errors="coerce"
            )

            coords = coords.dropna(
                subset=["LATITUDE", "LONGITUDE"]
            )

            coords = coords[
                coords["LATITUDE"].between(-90, 90)
                & coords["LONGITUDE"].between(-180, 180)
            ]

            map_data = data.groupby("STATION_NO").agg(
                NIVEAU_VIGILANCE=("NIVEAU_VIGILANCE",
                                  lambda x: x.mode().iloc[0]
                                  if not x.mode().empty else "INCONNU"),
                NB_MESURES=("STATION_NO", "size")
            ).reset_index()

            map_data = coords.merge(
                map_data, on="STATION_NO", how="left"
            )

            if map_data.empty:
                st.warning("Aucune coordonnée GPS valide.")
            else:
                center = [
                    map_data["LATITUDE"].mean(),
                    map_data["LONGITUDE"].mean()
                ]

                m = folium.Map(
                    location=center,
                    zoom_start=7,
                    control_scale=True
                )

                for _, row in map_data.iterrows():

                    level = row.get("NIVEAU_VIGILANCE", "INCONNU")

                    color = {
                        "STABLE": "green",
                        "VIGILANCE": "orange",
                        "ALERTE": "red"
                    }.get(level, "blue")

                    folium.CircleMarker(
                        location=[
                            row["LATITUDE"],
                            row["LONGITUDE"]
                        ],
                        radius=9,
                        color=color,
                        fill=True,
                        fill_opacity=0.8,
                        popup=(
                            f"Station : {row['STATION_NO']}<br>"
                            f"État : {level}<br>"
                            f"Mesures : {row['NB_MESURES']}"
                        )
                    ).add_to(m)

                st_folium(m, use_container_width=True, height=550)

                st.dataframe(map_data, use_container_width=True)

# =========================================================
# WATER QUALITY
# =========================================================

elif page == "Water Quality":

    st.subheader("Analyse de la qualité physico-chimique")

    parameter = st.selectbox(
        "Paramètre",
        PARAMETERS,
        format_func=lambda x: PARAMETER_LABELS[x]
    )

    plot_data = data.dropna(
        subset=[parameter, "DATE_TIME_HEURE"]
    )

    fig = px.scatter(
        plot_data,
        x="DATE_TIME_HEURE",
        y=parameter,
        color="NIVEAU_VIGILANCE",
        color_discrete_map=COLORS,
        title=PARAMETER_LABELS[parameter]
    )

    st.plotly_chart(fig, use_container_width=True)

    c1, c2, c3, c4 = st.columns(4)

    if not plot_data.empty:
        c1.metric("Moyenne", f"{plot_data[parameter].mean():.2f}")
        c2.metric("Médiane", f"{plot_data[parameter].median():.2f}")
        c3.metric("Minimum", f"{plot_data[parameter].min():.2f}")
        c4.metric("Maximum", f"{plot_data[parameter].max():.2f}")

    st.markdown("#### Statistiques descriptives")

    st.dataframe(
        data[PARAMETERS].describe().T,
        use_container_width=True
    )

# =========================================================
# AI DETECTION
# =========================================================

elif page == "AI Detection":

    st.subheader("Détection des anomalies par Isolation Forest")

    normal = data["ANOMALY_STATUS"].eq("NORMAL").sum()
    anomaly = data["ANOMALY_STATUS"].eq("ANOMALY").sum()

    c1, c2, c3 = st.columns(3)

    c1.metric("Normales", normal)
    c2.metric("Anomalies", anomaly)
    c3.metric(
        "Taux d'anomalies",
        f"{anomaly / len(data) * 100:.2f}%"
    )

    parameter = st.selectbox(
        "Variable à visualiser",
        PARAMETERS,
        key="ai_parameter"
    )

    fig = px.scatter(
        data,
        x="DATE_TIME_HEURE",
        y=parameter,
        color="ANOMALY_STATUS",
        color_discrete_map=COLORS,
        hover_data=["ANOMALY_SCORE"]
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Observations anormales")

    anomalies = data[
        data["ANOMALY_STATUS"] == "ANOMALY"
    ]

    st.dataframe(anomalies, use_container_width=True)

    st.download_button(
        "Exporter les anomalies",
        anomalies.to_csv(index=False).encode("utf-8-sig"),
        file_name="aquaguard_anomalies.csv",
        mime="text/csv"
    )

# =========================================================
# MULTIVARIATE ANALYSIS
# =========================================================

elif page == "Multivariate Analysis":

    st.subheader("Analyse multivariée des paramètres")

    numeric = data[PARAMETERS].apply(
        pd.to_numeric, errors="coerce"
    )

    complete = numeric.dropna()

    if len(complete) < 3:
        st.warning("Pas assez de mesures complètes pour cette analyse.")
    else:

        st.markdown("#### Matrice de corrélation")

        correlation = complete.corr()

        fig = px.imshow(
            correlation,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("#### Analyse en composantes principales (ACP)")

        scaler = StandardScaler()
        scaled = scaler.fit_transform(complete)

        pca = PCA(n_components=2)
        components_data = pca.fit_transform(scaled)

        pca_df = pd.DataFrame(
            components_data,
            columns=["Composante 1", "Composante 2"],
            index=complete.index
        )

        pca_df["NIVEAU_VIGILANCE"] = data.loc[
            complete.index, "NIVEAU_VIGILANCE"
        ].values

        fig = px.scatter(
            pca_df,
            x="Composante 1",
            y="Composante 2",
            color="NIVEAU_VIGILANCE",
            color_discrete_map=COLORS,
            title="Projection des observations sur les deux premières composantes"
        )

        st.plotly_chart(fig, use_container_width=True)

        variance = pca.explained_variance_ratio_ * 100

        a, b, c = st.columns(3)

        a.metric("Variance CP1", f"{variance[0]:.2f}%")
        b.metric("Variance CP2", f"{variance[1]:.2f}%")
        c.metric(
            "Variance cumulée",
            f"{variance.sum():.2f}%"
        )

        st.caption(
            "L'ACP synthétise les variations des paramètres. "
            "Elle ne constitue pas, à elle seule, un diagnostic de pollution."
        )

# =========================================================
# ALERT CENTER
# =========================================================

elif page == "Alert Center":

    st.subheader("Centre de gestion des alertes")

    level_options = alerts["NIVEAU_ALERTE"].dropna().unique().tolist()

    selected_levels = st.multiselect(
        "Filtrer les niveaux",
        level_options,
        default=level_options
    )

    view = alerts[
        alerts["NIVEAU_ALERTE"].isin(selected_levels)
    ].copy()

    c1, c2, c3 = st.columns(3)

    c1.metric("Événements", len(view))
    c2.metric(
        "Critiques",
        (view["NIVEAU_ALERTE"] == "CRITIQUE").sum()
    )
    c3.metric(
        "Anomalies IA",
        (view["NIVEAU_ALERTE"] == "ANOMALIE IA").sum()
    )

    st.dataframe(
        view.sort_values("DATE_DEBUT", ascending=False),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Exporter les alertes",
        view.to_csv(index=False).encode("utf-8-sig"),
        file_name="aquaguard_alerts.csv",
        mime="text/csv"
    )

    st.divider()

    st.markdown("#### Notifications par e-mail")

    st.caption(
        "Configuration facultative via variables d'environnement. "
        "Ne place jamais ton mot de passe dans le code source."
    )

    recipient = st.text_input("Adresse e-mail destinataire")

    if st.button("Envoyer un résumé des alertes"):

        smtp_user = os.getenv("AQUAGUARD_EMAIL")
        smtp_password = os.getenv("AQUAGUARD_EMAIL_PASSWORD")
        smtp_server = os.getenv("AQUAGUARD_SMTP_SERVER")
        smtp_port = os.getenv("AQUAGUARD_SMTP_PORT", "587")

        if not all([smtp_user, smtp_password, smtp_server, recipient]):
            st.error(
                "Configuration SMTP incomplète. "
                "Définis les variables d'environnement nécessaires."
            )
        else:
            try:
                message = EmailMessage()
                message["Subject"] = "AquaGuard AI - Rapport des alertes"
                message["From"] = smtp_user
                message["To"] = recipient

                message.set_content(
                    f"AquaGuard AI\n\n"
                    f"Nombre d'événements : {len(view)}\n"
                    f"Événements critiques : "
                    f"{(view['NIVEAU_ALERTE'] == 'CRITIQUE').sum()}\n\n"
                    "Consultez le tableau de bord pour les détails."
                )

                with smtplib.SMTP(
                    smtp_server, int(smtp_port)
                ) as server:
                    server.starttls()
                    server.login(smtp_user, smtp_password)
                    server.send_message(message)

                st.success("E-mail envoyé.")

            except Exception as error:
                st.error(f"Erreur d'envoi : {error}")

# =========================================================
# PDF REPORTS
# =========================================================

elif page == "PDF Reports":

    st.subheader("Génération des rapports PDF")

    st.write(
        "Le rapport comprend les indicateurs, les statistiques "
        "des paramètres et le résumé des alertes."
    )

    def generate_pdf(dataframe, alert_dataframe):

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=35,
            leftMargin=35,
            topMargin=40,
            bottomMargin=35
        )

        styles = getSampleStyleSheet()
        story = []

        story.append(
            Paragraph("AquaGuard AI", styles["Title"])
        )
        story.append(
            Paragraph(
                "Rapport de surveillance de la qualité de l'eau",
                styles["Heading2"]
            )
        )
        story.append(Spacer(1, 15))

        story.append(
            Paragraph(
                f"Date de génération : {pd.Timestamp.now():%d/%m/%Y %H:%M}",
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 12))

        total = len(dataframe)
        anomalies_count = dataframe["ANOMALY_STATUS"].eq("ANOMALY").sum()
        alerts_count = len(alert_dataframe)

        summary = [
            ["Indicateur", "Valeur"],
            ["Nombre d'observations", str(total)],
            ["Anomalies IA", str(anomalies_count)],
            ["Événements enregistrés", str(alerts_count)]
        ]

        table = Table(summary, colWidths=[260, 180])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#163A59")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 7)
        ]))

        story.append(table)
        story.append(Spacer(1, 20))

        story.append(
            Paragraph("Statistiques physico-chimiques",
                      styles["Heading2"])
        )

        stats = dataframe[PARAMETERS].describe().round(2)

        stats_data = [["Paramètre", "Moyenne", "Minimum", "Maximum"]]

        for parameter in PARAMETERS:
            stats_data.append([
                PARAMETER_LABELS[parameter],
                str(stats.loc["mean", parameter]),
                str(stats.loc["min", parameter]),
                str(stats.loc["max", parameter])
            ])

        stats_table = Table(
            stats_data,
            colWidths=[190, 80, 80, 80]
        )

        stats_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#163A59")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("PADDING", (0, 0), (-1, -1), 6)
        ]))

        story.append(stats_table)
        story.append(Spacer(1, 20))

        story.append(
            Paragraph("Répartition des événements",
                      styles["Heading2"])
        )

        if not alert_dataframe.empty:
            event_counts = (
                alert_dataframe["NIVEAU_ALERTE"]
                .value_counts()
            )

            event_data = [["Niveau", "Nombre"]]

            for level, count in event_counts.items():
                event_data.append([str(level), str(count)])

            event_table = Table(event_data, colWidths=[260, 180])
            event_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#163A59")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 7)
            ]))

            story.append(event_table)

        story.append(Spacer(1, 20))

        story.append(
            Paragraph(
                "Note méthodologique : les classifications et anomalies "
                "sont des résultats expérimentaux du système. "
                "Elles nécessitent une validation environnementale "
                "et ne constituent pas une certification de potabilité.",
                styles["Italic"]
            )
        )

        document.build(story)

        buffer.seek(0)
        return buffer.getvalue()

    if st.button("Générer le rapport PDF", type="primary"):

        try:
            pdf = generate_pdf(data, alerts)

            st.download_button(
                "Télécharger le rapport AquaGuard AI",
                data=pdf,
                file_name="AquaGuard_AI_Rapport.pdf",
                mime="application/pdf"
            )

            st.success("Rapport PDF généré.")

        except Exception as error:
            st.error(f"Erreur de génération : {error}")

# =========================================================
# DATA EXPLORER
# =========================================================

elif page == "Data Explorer":

    st.subheader("Explorateur des données")

    search = st.text_input("Rechercher une valeur")

    display = data.copy()

    if search:
        mask = display.astype(str).apply(
            lambda col: col.str.contains(
                search, case=False, na=False
            )
        ).any(axis=1)

        display = display[mask]

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Télécharger les données filtrées",
        display.to_csv(index=False).encode("utf-8-sig"),
        file_name="aquaguard_data.csv",
        mime="text/csv"
    )

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "AquaGuard AI V2 | Water Quality Monitoring | "
    "Machine Learning | Environmental Intelligence"
)

st.caption(
    "Les classifications sont expérimentales et ne remplacent "
    "pas les analyses réglementaires de laboratoire."
)
