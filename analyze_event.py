
import pandas as pd

# Chargement des données
df = pd.read_csv(
    "water_quality_classified.csv",
    encoding="utf-8-sig"
)

# Conversion des dates
df["DATE_TIME_HEURE"] = pd.to_datetime(
    df["DATE_TIME_HEURE"],
    errors="coerce"
)

# Paramètres étudiés
parameters = [
    "TURBIDITÉ",
    "PH",
    "CONDUCTANCE SPÉCIFIQUE",
    "TEMPÉRATURE EAU",
    "OXYGÈNE DISSOUS",
    "OXYGÈNE DISSOUS % SATURATION"
]

# Fenêtre d'étude
start = "2025-04-10"
end = "2025-04-15"

event = df[
    (df["DATE_TIME_HEURE"] >= start) &
    (df["DATE_TIME_HEURE"] < end)
].copy()

print("\n========== AQUAGUARD AI ==========")
print("INVESTIGATION DE L'EVENEMENT DU 12 AVRIL 2025")

print("\n1. NOMBRE D'OBSERVATIONS")
print("Observations :", len(event))

print("\n2. STATISTIQUES DES PARAMETRES")

available = [
    col for col in parameters
    if col in event.columns
]

print(
    event[available].describe().round(2).to_string()
)

print("\n3. EVOLUTION JOURNALIERE DE LA TURBIDITE")

event["JOUR"] = event["DATE_TIME_HEURE"].dt.date

daily = event.groupby("JOUR").agg(
    TURBIDITE_MOYENNE=("TURBIDITÉ", "mean"),
    TURBIDITE_MAX=("TURBIDITÉ", "max"),
    TURBIDITE_MEDIANE=("TURBIDITÉ", "median"),
    NOMBRE_MESURES=("TURBIDITÉ", "count")
)

print(daily.round(2).to_string())

print("\n4. CORRELATION ENTRE PARAMETRES")

print(
    event[available]
    .corr()
    .round(3)
    .to_string()
)

print("\n5. OBSERVATIONS AVEC TURBIDITE SUPERIEURE A 200 NTU")

high = event[event["TURBIDITÉ"] > 200]

display_columns = [
    "DATE_TIME_HEURE",
    "TURBIDITÉ",
    "PH",
    "CONDUCTANCE SPÉCIFIQUE",
    "TEMPÉRATURE EAU",
    "OXYGÈNE DISSOUS",
    "ANOMALY_STATUS"
]

display_columns = [
    col for col in display_columns
    if col in high.columns
]

print(
    high[display_columns]
    .sort_values("DATE_TIME_HEURE")
    .to_string(index=False)
)

# Export de la fenêtre étudiée
event.to_csv(
    "event_april_2025.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFichier créé : event_april_2025.csv")
print("Investigation terminée.")
