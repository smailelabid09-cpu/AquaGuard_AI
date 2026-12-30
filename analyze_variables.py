
import pandas as pd

# Chargement du dataset
df = pd.read_csv(
    "water_quality.csv",
    encoding="cp1252"
)

# Conversion des dates
df["DATE_TIME_HEURE"] = pd.to_datetime(
    df["DATE_TIME_HEURE"],
    errors="coerce"
)

# Analyse des variables
print("\n========== VARIABLES IDENTIFIÉES ==========\n")

variables = df.groupby(
    ["VMV_CODE", "VARIABLE", "VARIABLE_FR", "UNIT_UNITÉ"]
).agg(
    Nombre_mesures=("VALUE_VALEUR", "count"),
    Minimum=("VALUE_VALEUR", "min"),
    Maximum=("VALUE_VALEUR", "max"),
    Moyenne=("VALUE_VALEUR", "mean"),
    Mediane=("VALUE_VALEUR", "median"),
    Ecart_type=("VALUE_VALEUR", "std")
).reset_index()

print(variables.to_string(index=False))

# Analyse temporelle
print("\n========== PÉRIODE DES DONNÉES ==========")

print("Date début :", df["DATE_TIME_HEURE"].min())
print("Date fin   :", df["DATE_TIME_HEURE"].max())

# Répartition par station
print("\n========== STATIONS ==========")
print(df["STATION_NO"].value_counts())

# Vérification des statuts
print("\n========== STATUTS ==========")
print(df["STATUS_STATUT"].value_counts())
