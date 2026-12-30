
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# ==========================================
# AQUAGUARD AI - EXPLORATORY DATA ANALYSIS
# ==========================================

BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "water_quality_prepared.csv"
OUTPUT_DIR = BASE_DIR / "eda_results"

OUTPUT_DIR.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid")

# ==========================================
# 1. CHARGEMENT DES DONNEES
# ==========================================

print("\n========== AQUAGUARD AI - EDA ==========")

if not DATA_FILE.exists():
    raise FileNotFoundError("Dataset préparé introuvable.")

df = pd.read_csv(DATA_FILE)

df["DATE_TIME_HEURE"] = pd.to_datetime(
    df["DATE_TIME_HEURE"],
    errors="coerce"
)

parameters = [
    "PH",
    "CONDUCTANCE SPÉCIFIQUE",
    "TEMPÉRATURE EAU",
    "TURBIDITÉ",
    "OXYGÈNE DISSOUS",
    "OXYGÈNE DISSOUS % SATURATION"
]

available = [p for p in parameters if p in df.columns]

if len(available) != 6:
    raise ValueError(
        f"Six paramètres attendus, {len(available)} trouvés : {available}"
    )

# ==========================================
# 2. STATISTIQUES DESCRIPTIVES
# ==========================================

print("\n1. STATISTIQUES DESCRIPTIVES")

stats = df[available].describe().T

print(stats)

stats.to_csv(
    OUTPUT_DIR / "statistiques_descriptives.csv",
    encoding="utf-8-sig"
)

# ==========================================
# 3. DISTRIBUTION DES PARAMETRES
# ==========================================

print("\n2. DISTRIBUTION DES PARAMETRES")

for parameter in available:

    plt.figure(figsize=(9, 5))

    sns.histplot(
        df[parameter].dropna(),
        kde=True,
        bins=40
    )

    plt.title(f"Distribution : {parameter}")
    plt.xlabel(parameter)
    plt.ylabel("Fréquence")
    plt.tight_layout()

    filename = parameter.replace(" ", "_")
    plt.savefig(
        OUTPUT_DIR / f"distribution_{filename}.png",
        dpi=150
    )

    plt.close()

# ==========================================
# 4. DETECTION VISUELLE DES VALEURS EXTREMES
# ==========================================

print("\n3. ANALYSE DES VALEURS EXTREMES")

outlier_results = []

for parameter in available:

    values = df[parameter].dropna()

    Q1 = values.quantile(0.25)
    Q3 = values.quantile(0.75)
    IQR = Q3 - Q1

    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    outliers = values[
        (values < lower) | (values > upper)
    ]

    outlier_results.append({
        "Parametre": parameter,
        "Q1": Q1,
        "Q3": Q3,
        "Seuil_inferieur": lower,
        "Seuil_superieur": upper,
        "Nombre_valeurs_extremes": len(outliers)
    })

    print(
        parameter,
        "=>",
        len(outliers),
        "valeurs extrêmes"
    )

    plt.figure(figsize=(9, 4))

    sns.boxplot(x=values)

    plt.title(f"Boxplot : {parameter}")
    plt.tight_layout()

    filename = parameter.replace(" ", "_")

    plt.savefig(
        OUTPUT_DIR / f"boxplot_{filename}.png",
        dpi=150
    )

    plt.close()

pd.DataFrame(outlier_results).to_csv(
    OUTPUT_DIR / "analyse_valeurs_extremes.csv",
    index=False,
    encoding="utf-8-sig"
)

# ==========================================
# 5. MATRICE DE CORRELATION
# ==========================================

print("\n4. MATRICE DE CORRELATION")

correlation = df[available].corr(method="pearson")

print(correlation.round(3))

plt.figure(figsize=(11, 8))

sns.heatmap(
    correlation,
    annot=True,
    cmap="coolwarm",
    center=0,
    fmt=".2f",
    linewidths=0.5
)

plt.title("Matrice de corrélation - AquaGuard AI")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "matrice_correlation.png",
    dpi=180
)

plt.close()

correlation.to_csv(
    OUTPUT_DIR / "matrice_correlation.csv",
    encoding="utf-8-sig"
)

# ==========================================
# 6. EVOLUTION TEMPORELLE
# ==========================================

print("\n5. EVOLUTION TEMPORELLE")

df = df.sort_values("DATE_TIME_HEURE")

for parameter in available:

    plt.figure(figsize=(13, 5))

    plt.plot(
        df["DATE_TIME_HEURE"],
        df[parameter],
        linewidth=0.8
    )

    plt.title(f"Evolution temporelle : {parameter}")
    plt.xlabel("Date")
    plt.ylabel(parameter)

    plt.xticks(rotation=30)
    plt.tight_layout()

    filename = parameter.replace(" ", "_")

    plt.savefig(
        OUTPUT_DIR / f"evolution_{filename}.png",
        dpi=150
    )

    plt.close()

# ==========================================
# 7. ANALYSE DE COMPLETUDE
# ==========================================

print("\n6. ANALYSE DE COMPLETUDE")

missing = df[available].isnull().sum()

completeness = (
    df[available].notna().mean() * 100
).round(2)

print("\nValeurs manquantes :")
print(missing)

print("\nComplétude (%) :")
print(completeness)

completeness.to_csv(
    OUTPUT_DIR / "completude.csv",
    encoding="utf-8-sig"
)

# ==========================================
# 8. RAPPORT FINAL
# ==========================================

print("\n========== ANALYSE TERMINÉE ==========")

print("Nombre d'observations :", len(df))
print("Nombre de paramètres :", len(available))

print("Résultats enregistrés dans :")
print(OUTPUT_DIR)

print("\nAQUAGUARD AI - EDA SUCCESS")
