
import pandas as pd

from quality_classification import classify_dataframe

# Chargement des résultats de détection d'anomalies
df = pd.read_csv(
    "anomaly_detection_results.csv",
    encoding="utf-8-sig"
)

# Classification de la qualité de l'eau
results = classify_dataframe(df)

# Affichage des résultats
print("\n========== AQUAGUARD AI ==========")
print("CLASSIFICATION DE LA QUALITÉ DE L'EAU")

print("\nRépartition des niveaux de vigilance :")

print(
    results["NIVEAU_VIGILANCE"]
    .value_counts(dropna=False)
)

print("\nExemples de résultats :")

columns_to_display = [
    "DATE_TIME_HEURE",
    "PH",
    "TURBIDITÉ",
    "OXYGÈNE DISSOUS",
    "NIVEAU_VIGILANCE",
    "EXPLICATION_CLASSIFICATION"
]

available_columns = [
    col for col in columns_to_display
    if col in results.columns
]

print(results[available_columns].head(10).to_string(index=False))

# Exportation
results.to_csv(
    "water_quality_classified.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nFichier créé : water_quality_classified.csv")
