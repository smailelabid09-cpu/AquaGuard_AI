
import pandas as pd
import numpy as np

# ==========================================
# AQUAGUARD AI - VERSION 2
# MOTEUR DE REGROUPEMENT DES ALERTES
# ==========================================

INPUT_FILE = "water_quality_classified.csv"
OUTPUT_FILE = "environmental_alerts.csv"

WARNING_THRESHOLD = 5
CRITICAL_THRESHOLD = 50
MAX_GAP_HOURS = 2


def main():

    df = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")

    df["DATE_TIME_HEURE"] = pd.to_datetime(
        df["DATE_TIME_HEURE"],
        errors="coerce"
    )

    df["TURBIDITÉ"] = pd.to_numeric(
        df["TURBIDITÉ"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["DATE_TIME_HEURE"]
    ).sort_values("DATE_TIME_HEURE").copy()

    # Détection des anomalies IA
    if "ANOMALY_STATUS" in df.columns:
        df["ANOMALIE_IA"] = (
            df["ANOMALY_STATUS"]
            .astype(str)
            .str.upper()
            .eq("ANOMALY")
        )
    else:
        df["ANOMALIE_IA"] = False

    # --------------------------------------
    # 1. Classification des déclencheurs
    # --------------------------------------

    conditions = [
        df["TURBIDITÉ"] > CRITICAL_THRESHOLD,

        (
            (df["TURBIDITÉ"] <= CRITICAL_THRESHOLD) &
            df["ANOMALIE_IA"]
        ),

        (
            (df["TURBIDITÉ"] > WARNING_THRESHOLD) &
            (df["TURBIDITÉ"] <= CRITICAL_THRESHOLD) &
            (~df["ANOMALIE_IA"])
        )
    ]

    choices = [
        "CRITIQUE",
        "ANOMALIE IA",
        "VIGILANCE"
    ]

    df["NIVEAU_ALERTE"] = np.select(
        conditions,
        choices,
        default=""
    )

    triggered = df[
        df["NIVEAU_ALERTE"] != ""
    ].copy()

    # --------------------------------------
    # 2. Regroupement par niveau
    # --------------------------------------

    records = []
    event_id = 0

    for level in ["CRITIQUE", "ANOMALIE IA", "VIGILANCE"]:

        subset = triggered[
            triggered["NIVEAU_ALERTE"] == level
        ].copy()

        if subset.empty:
            continue

        subset = subset.sort_values(
            "DATE_TIME_HEURE"
        )

        gaps = (
            subset["DATE_TIME_HEURE"]
            .diff()
            .dt.total_seconds() / 3600
        )

        subset["NEW_EVENT"] = (
            gaps.isna() | (gaps > MAX_GAP_HOURS)
        )

        subset["GROUP_ID"] = (
            subset["NEW_EVENT"].cumsum()
        )

        for _, group in subset.groupby("GROUP_ID"):

            event_id += 1

            turbidity = group["TURBIDITÉ"]

            start = group["DATE_TIME_HEURE"].min()
            end = group["DATE_TIME_HEURE"].max()

            duration = (
                end - start
            ).total_seconds() / 3600

            records.append({

                "ID_EVENEMENT": event_id,

                "NIVEAU_ALERTE": level,

                "DATE_DEBUT": start,

                "DATE_FIN": end,

                "DUREE_HEURES": round(duration, 2),

                "NB_OBSERVATIONS": len(group),

                "TURBIDITE_MOYENNE": round(
                    turbidity.mean(), 2
                ),

                "TURBIDITE_MAXIMALE": round(
                    turbidity.max(), 2
                ),

                "NB_ANOMALIES_IA": int(
                    group["ANOMALIE_IA"].sum()
                )

            })

    # --------------------------------------
    # 3. Exportation du rapport
    # --------------------------------------

    report = pd.DataFrame(records)

    if report.empty:
        print("Aucun événement détecté.")
        return

    report = report.sort_values(
        "DATE_DEBUT"
    ).reset_index(drop=True)

    report.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    # --------------------------------------
    # 4. Résultats
    # --------------------------------------

    print("\n========== AQUAGUARD AI ==========")
    print("RAPPORT DES ALERTES - VERSION 2")

    print("\nNombre d'observations déclenchantes :",
          len(triggered))

    print("Nombre total d'événements :",
          len(report))

    print("\nRépartition des événements :")

    print(
        report["NIVEAU_ALERTE"]
        .value_counts()
        .to_string()
    )

    print("\nÉvénements critiques :")

    critical = report[
        report["NIVEAU_ALERTE"] == "CRITIQUE"
    ]

    print(
        critical.to_string(index=False)
    )

    print("\nFichier créé :", OUTPUT_FILE)


if __name__ == "__main__":
    main()
