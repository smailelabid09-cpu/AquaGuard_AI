
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.impute import SimpleImputer
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline

# ==========================================
# AQUAGUARD AI - ANOMALY DETECTION ENGINE
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "water_quality_prepared.csv"
MODEL_DIR = BASE_DIR / "models"
OUTPUT_FILE = BASE_DIR / "anomaly_detection_results.csv"

MODEL_DIR.mkdir(exist_ok=True)

FEATURES = [
    "PH",
    "CONDUCTANCE SPÉCIFIQUE",
    "TEMPÉRATURE EAU",
    "TURBIDITÉ",
    "OXYGÈNE DISSOUS",
    "OXYGÈNE DISSOUS % SATURATION"
]

# ==========================================
# 1. CHARGEMENT DES DONNEES
# ==========================================

print("\n========== AQUAGUARD AI ==========")
print("Chargement des données...")

if not DATA_FILE.exists():
    raise FileNotFoundError(
        f"Dataset introuvable : {DATA_FILE}"
    )

df = pd.read_csv(DATA_FILE)

required_columns = [
    "STATION_NO",
    "DATE_TIME_HEURE"
] + FEATURES

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Colonnes manquantes : {missing_columns}"
    )

df["DATE_TIME_HEURE"] = pd.to_datetime(
    df["DATE_TIME_HEURE"],
    errors="coerce"
)

# ==========================================
# 2. PREPARATION DES VARIABLES
# ==========================================

X = df[FEATURES].apply(
    pd.to_numeric,
    errors="coerce"
)

# Supprimer uniquement les lignes
# sans aucune mesure exploitable

valid_rows = (
    X.notna().any(axis=1)
    & df["DATE_TIME_HEURE"].notna()
)

X = X.loc[valid_rows].copy()
metadata = df.loc[valid_rows].copy()

if len(X) == 0:
    raise ValueError("Aucune observation exploitable.")

print("Observations :", len(X))
print("Paramètres :", len(FEATURES))

print("\nValeurs manquantes :")
print(X.isnull().sum())

# ==========================================
# 3. CONSTRUCTION DU PIPELINE IA
# ==========================================

print("\nPréparation des données...")

pipeline = Pipeline([
    (
        "imputer",
        SimpleImputer(strategy="median")
    ),
    (
        "model",
        IsolationForest(
            n_estimators=300,
            contamination="auto",
            random_state=42,
            n_jobs=-1
        )
    )
])

# ==========================================
# 4. ENTRAINEMENT
# ==========================================

print("\nEntraînement Isolation Forest...")

pipeline.fit(X)

# ==========================================
# 5. DETECTION DES ANOMALIES
# ==========================================

predictions = pipeline.predict(X)

scores = pipeline.decision_function(X)

# ==========================================
# 6. CONSTRUCTION DES RESULTATS
# ==========================================

# Conserver toutes les informations originales
results = metadata.copy()

# Ajouter les six paramètres physiques
for col in FEATURES:
    results[col] = X[col]

# Ajouter les prédictions IA
results["ANOMALY_STATUS"] = np.where(
    predictions == -1,
    "ANOMALY",
    "NORMAL"
)

# Ajouter le score d'anomalie
results["ANOMALY_SCORE"] = scores

# Ajouter un indicateur numérique
results["ANOMALY_FLAG"] = np.where(
    predictions == -1,
    1,
    0
)

# Trier chronologiquement
results = results.sort_values(
    "DATE_TIME_HEURE"
).reset_index(drop=True)

# ==========================================
# 7. EVALUATION DES RESULTATS
# ==========================================

normal = int((predictions == 1).sum())
anomalies = int((predictions == -1).sum())

total = len(predictions)

taux = (
    anomalies / total * 100
    if total > 0 else 0
)

print("\n========== RESULTATS ==========")

print("Observations totales :", total)
print("Observations normales :", normal)
print("Anomalies détectées :", anomalies)

print(
    "Taux d'anomalies :",
    round(taux, 2),
    "%"
)

print("\nExemples d'anomalies :")

print(
    results.loc[
        results["ANOMALY_STATUS"] == "ANOMALY",
        [
            "STATION_NO",
            "DATE_TIME_HEURE"
        ] + FEATURES + [
            "ANOMALY_SCORE",
            "ANOMALY_STATUS"
        ]
    ].head(10).to_string(index=False)
)

# ==========================================
# 8. EXPORTATION DES RESULTATS
# ==========================================

results.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\nFichier des résultats sauvegardé :")
print(OUTPUT_FILE.name)

# ==========================================
# 9. SAUVEGARDE DU MODELE
# ==========================================

model_path = (
    MODEL_DIR / "isolation_forest_pipeline.pkl"
)

joblib.dump(
    pipeline,
    model_path
)

print("\nModèle sauvegardé :")
print(model_path)

# ==========================================
# 10. VERIFICATION FINALE
# ==========================================

print("\n========== VERIFICATION ==========")

print("Dimensions du fichier :", results.shape)

print("\nColonnes disponibles :")
print(results.columns.tolist())

print("\nValeurs manquantes des paramètres :")
print(results[FEATURES].isnull().sum())

print("\nAQUAGUARD AI - TRAINING COMPLETED")
