
import pandas as pd
from pathlib import Path

# Chemin du fichier CSV
file_path = Path("data/donnees_brutes.csv")

if not file_path.exists():
    print("ERREUR : fichier CSV introuvable.")
    print("Vérifie le nom du fichier dans le dossier data.")
    exit()

# Essayer plusieurs encodages
encodings = ["utf-8", "utf-8-sig", "cp1252", "latin1"]

df = None

for encoding in encodings:
    try:
        df = pd.read_csv(
            file_path,
            encoding=encoding,
            sep=None,
            engine="python"
        )
        print(f"\nEncodage utilisé : {encoding}")
        break

    except UnicodeDecodeError:
        print(f"Encodage incompatible : {encoding}")

    except Exception as error:
        print("Erreur de lecture :", error)
        exit()

if df is None:
    print("Impossible de lire le fichier.")
    exit()

print("\n========== AQUAGUARD AI ==========")

print("\n1. Dimensions du dataset :")
print(df.shape)

print("\n2. Colonnes disponibles :")
print(df.columns.tolist())

print("\n3. Aperçu des données :")
print(df.head(10).to_string())

print("\n4. Informations générales :")
df.info()

print("\n5. Valeurs manquantes :")
print(df.isnull().sum())

print("\n6. Nombre de doublons :")
print(df.duplicated().sum())

print("\n7. Statistiques descriptives :")
print(df.describe(include="all").to_string())

print("\n========== INSPECTION TERMINÉE ==========")
