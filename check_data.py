
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

FILES = [
    "water_quality_prepared.csv",
    "water_quality_classified.csv",
    "anomaly_detection_results.csv",
    "environmental_alerts.csv"
]

for filename in FILES:

    path = BASE_DIR / filename

    print("\n" + "=" * 65)
    print("FICHIER :", filename)
    print("=" * 65)

    if not path.exists():
        print("Fichier introuvable.")
        continue

    df = pd.read_csv(path, encoding="utf-8-sig")

    print("Nombre de lignes :", len(df))
    print("Nombre de colonnes :", len(df.columns))

    print("\nColonnes disponibles :")

    for col in df.columns:
        print("-", col)

    if "STATION_NO" in df.columns:
        print("\nStations disponibles :")
        print(df["STATION_NO"].dropna().unique()[:20])

    print("\nPremières observations :")
    print(df.head(3).to_string(index=False))
