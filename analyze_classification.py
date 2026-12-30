
import pandas as pd

df = pd.read_csv(
    "water_quality_classified.csv",
    encoding="utf-8-sig"
)

parameters = [
    "PH",
    "TURBIDITÉ",
    "OXYGÈNE DISSOUS",
    "OXYGÈNE DISSOUS % SATURATION",
    "CONDUCTANCE SPÉCIFIQUE"
]

print("\n========== ANALYSE DE CLASSIFICATION ==========")

for parameter in parameters:

    column = f"STATUT_{parameter}"

    if column not in df.columns:
        continue

    print(f"\n--- {parameter} ---")

    print(
        df[column]
        .value_counts(dropna=False)
        .to_string()
    )

print("\n========== ALERTES PAR PARAMÈTRE ==========")

for parameter in parameters:

    column = f"STATUT_{parameter}"

    if column not in df.columns:
        continue

    count = (df[column] == "ALERTE").sum()

    print(f"{parameter} : {count} alertes")

print("\n========== CLASSIFICATION GLOBALE ==========")

print(
    df["NIVEAU_VIGILANCE"]
    .value_counts()
    .to_string()
)
