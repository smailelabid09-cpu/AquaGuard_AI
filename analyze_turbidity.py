
import pandas as pd

df = pd.read_csv(
    "water_quality_classified.csv",
    encoding="utf-8-sig"
)

turbidity = pd.to_numeric(
    df["TURBIDITÉ"],
    errors="coerce"
).dropna()

print("\n========== AQUAGUARD AI ==========")
print("ANALYSE APPROFONDIE DE LA TURBIDITÉ")

print("\n1. STATISTIQUES DESCRIPTIVES")

print(turbidity.describe(
    percentiles=[0.25, 0.50, 0.75, 0.90, 0.95, 0.99]
))

print("\n2. RÉPARTITION PAR INTERVALLE")

bins = [0, 5, 10, 20, 50, 100, 200, float("inf")]

labels = [
    "0 à 5 NTU",
    "5 à 10 NTU",
    "10 à 20 NTU",
    "20 à 50 NTU",
    "50 à 100 NTU",
    "100 à 200 NTU",
    "Plus de 200 NTU"
]

distribution = pd.cut(
    turbidity,
    bins=bins,
    labels=labels,
    include_lowest=True
)

print(distribution.value_counts(sort=False))

print("\n3. LES 20 VALEURS LES PLUS ÉLEVÉES")

columns = [
    "DATE_TIME_HEURE",
    "TURBIDITÉ",
    "NIVEAU_VIGILANCE",
    "ANOMALY_STATUS"
]

available = [col for col in columns if col in df.columns]

print(
    df.nlargest(20, "TURBIDITÉ")[available]
    .to_string(index=False)
)

print("\n4. NOMBRE DE MESURES MANQUANTES")

print(df["TURBIDITÉ"].isna().sum())

print("\nAnalyse terminée.")
