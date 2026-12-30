
import pandas as pd
from pathlib import Path

# ==========================================
# AQUAGUARD AI - DATA PREPARATION
# ==========================================

BASE_DIR = Path(__file__).parent

# 1. CHARGEMENT
# ==========================================

files = [
    f for f in BASE_DIR.glob("*.csv")
    if f.name != "water_quality_prepared.csv"
]

if len(files) == 0:
    raise FileNotFoundError("Aucun dataset CSV trouvé.")

if len(files) > 1:
    print("Plusieurs fichiers CSV détectés :")
    for i, f in enumerate(files):
        print(f"{i + 1}. {f.name}")

    raise ValueError(
        "Conserve un seul dataset source ou indique son nom explicitement."
    )

source = files[0]

df = pd.read_csv(source, encoding="cp1252")

print("Dataset :", source.name)
print("Dimensions initiales :", df.shape)

# Vérification des colonnes nécessaires
required = [
    "STATION_NO",
    "DATE_TIME_HEURE",
    "VALUE_VALEUR",
    "VARIABLE_FR"
]

missing_columns = set(required) - set(df.columns)

if missing_columns:
    raise ValueError(
        f"Colonnes absentes : {missing_columns}"
    )

# 2. NETTOYAGE
# ==========================================

df["DATE_TIME_HEURE"] = pd.to_datetime(
    df["DATE_TIME_HEURE"],
    errors="coerce"
)

df["VALUE_VALEUR"] = pd.to_numeric(
    df["VALUE_VALEUR"],
    errors="coerce"
)

df = df.dropna(
    subset=[
        "STATION_NO",
        "DATE_TIME_HEURE",
        "VALUE_VALEUR",
        "VARIABLE_FR"
    ]
)

df["VARIABLE_FR"] = df["VARIABLE_FR"].str.strip()

# 3. DOUBLONS
# ==========================================

duplicate_count = df.duplicated(
    subset=[
        "STATION_NO",
        "DATE_TIME_HEURE",
        "VARIABLE_FR"
    ]
).sum()

print("\nDoublons détectés :", duplicate_count)

# 4. TRANSFORMATION HORIZONTALE
# ==========================================

wide = df.pivot_table(
    index=["STATION_NO", "DATE_TIME_HEURE"],
    columns="VARIABLE_FR",
    values="VALUE_VALEUR",
    aggfunc="median"
).reset_index()

wide.columns.name = None

# 5. VERIFICATION DES SIX PARAMETRES
# ==========================================

parameters = [
    "PH",
    "CONDUCTANCE SPÉCIFIQUE",
    "TEMPÉRATURE EAU",
    "TURBIDITÉ",
    "OXYGÈNE DISSOUS",
    "OXYGÈNE DISSOUS % SATURATION"
]

print("\n========== PARAMÈTRES ==========")

for p in parameters:
    if p in wide.columns:
        print("[OK]", p)
    else:
        print("[ABSENT]", p)

# 6. COMPLETUDE
# ==========================================

print("\n========== COMPLETUDE ==========")

print("Dimensions finales :", wide.shape)

print("\nValeurs manquantes :")
print(wide.isnull().sum())

print("\nComplétude (%) :")
print(
    (wide.notna().mean() * 100).round(2)
)

# 7. ANALYSE TEMPORELLE
# ==========================================

wide = wide.sort_values(
    ["STATION_NO", "DATE_TIME_HEURE"]
)

print("\nDébut :", wide["DATE_TIME_HEURE"].min())
print("Fin :", wide["DATE_TIME_HEURE"].max())

print("\nIntervalles temporels :")

for station, group in wide.groupby("STATION_NO"):
    print(
        station,
        group["DATE_TIME_HEURE"]
        .diff()
        .value_counts()
        .head()
    )

# 8. EXPORTATION
# ==========================================

output = BASE_DIR / "water_quality_prepared.csv"

wide.to_csv(
    output,
    index=False,
    encoding="utf-8-sig"
)

print("\n================================")
print("AQUAGUARD AI")
print("Préparation terminée.")
print("Fichier :", output)
print("================================")
