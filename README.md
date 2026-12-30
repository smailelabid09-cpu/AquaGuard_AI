# 🌊 AquaGuard AI
### Plateforme intelligente de surveillance de la qualité de l'eau et de détection des anomalies

**AquaGuard AI** est un projet basé sur l'intelligence artificielle visant à surveiller la qualité de l'eau, analyser les paramètres physico-chimiques, détecter les anomalies et générer des alertes environnementales.

---

## 📌 1. Présentation du projet

La surveillance de la qualité de l'eau constitue un enjeu majeur pour la protection de l'environnement et la santé publique.

Le projet **AquaGuard AI** propose une plateforme intelligente permettant d'exploiter les données relatives à la qualité de l'eau grâce aux techniques d'analyse de données et d'apprentissage automatique (Machine Learning).

La plateforme permet d'analyser les mesures disponibles, d'identifier les comportements anormaux et de faciliter l'interprétation des résultats à travers un tableau de bord interactif.

## 🎯 2. Objectifs du projet

Les principaux objectifs d'AquaGuard AI sont :

- Surveiller les paramètres de qualité de l'eau.
- Analyser les variations des indicateurs environnementaux.
- Classifier les données relatives à la qualité de l'eau.
- Détecter automatiquement les anomalies à l'aide de l'intelligence artificielle.
- Identifier les événements inhabituels.
- Générer des alertes environnementales.
- Présenter les résultats à travers des visualisations interactives.

## 🚀 3. Fonctionnalités principales

### 3.1. Surveillance de la qualité de l'eau
Analyse et visualisation des mesures disponibles afin de suivre l'évolution des paramètres de qualité de l'eau.

### 3.2. Détection des anomalies par intelligence artificielle
Utilisation de techniques de Machine Learning pour identifier les observations présentant des comportements inhabituels.

### 3.3. Classification de la qualité de l'eau
Analyse et classification des observations à partir des données disponibles.

### 3.4. Analyse de la turbidité
Étude des variations de la turbidité et de leur évolution dans les données collectées.

### 3.5. Analyse des événements environnementaux
Examen des événements susceptibles d'être associés à des variations inhabituelles de la qualité de l'eau.

### 3.6. Génération des alertes environnementales
Production d'alertes à partir des résultats de l'analyse et de la détection des anomalies.

### 3.7. Tableau de bord interactif
Visualisation des indicateurs, des résultats d'analyse et des anomalies à travers une application web développée avec Streamlit.

## 🧠 4. Technologies et outils utilisés

| Technologie | Utilisation |
|---|---|
| Python | Développement et traitement des données |
| Streamlit | Création du tableau de bord interactif |
| Pandas | Manipulation des données |
| NumPy | Calcul numérique |
| Scikit-learn | Apprentissage automatique |
| Matplotlib | Visualisation graphique |
| Seaborn | Analyse et visualisation statistique |
| Plotly | Graphiques interactifs |
| Joblib | Sauvegarde et chargement des modèles |

## 📁 5. Architecture du projet

```text
AquaGuard_AI/
│
├── app.py
│
├── analyze_classification.py
├── analyze_event.py
├── analyze_turbidity.py
├── analyze_variables.py
├── check_data.py
├── eda_analysis.py
├── generate_alerts.py
├── inspect_data.py
├── prepare_dataset.py
├── quality_classification.py
├── train_anomaly_model.py
├── visualize_anomalies.py
│
├── data/
├── models/
├── eda_results/
├── notebooks/
│
├── water_quality.csv
├── water_quality_prepared.csv
├── water_quality_classified.csv
├── event_april_2025.csv
├── stations_coordinates.csv
├── anomaly_detection_results.csv
├── environmental_alerts.csv
│
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ 6. Installation et exécution

### Étape 1 : Cloner le dépôt GitHub

```bash
git clone https://github.com/smailelabid09-cpu/AquaGuard_AI.git
cd AquaGuard_AI
```

### Étape 2 : Créer un environnement virtuel

```bash
python -m venv venv
```

### Étape 3 : Activer l'environnement virtuel

Sous Windows :

```bash
venv\Scripts\activate
```

### Étape 4 : Installer les dépendances

```bash
pip install -r requirements.txt
```

### Étape 5 : Lancer l'application

```bash
streamlit run app.py
```

## 🌐 7. Déploiement en ligne

L'application AquaGuard AI est hébergée sur **Streamlit Community Cloud**.

**Lien de l'application :** [Accéder à AquaGuard AI](INSERER_ICI_LE_LIEN_STREAMLIT)

**Dépôt GitHub :** [Consulter le code source](https://github.com/smailelabid09-cpu/AquaGuard_AI)

## 📊 8. Organisation des modules

| Module | Fichier Python |
|---|---|
| Préparation des données | `prepare_dataset.py` |
| Analyse exploratoire | `eda_analysis.py` |
| Classification | `quality_classification.py` |
| Détection des anomalies | `train_anomaly_model.py` |
| Analyse de la turbidité | `analyze_turbidity.py` |
| Analyse des événements | `analyze_event.py` |
| Génération des alertes | `generate_alerts.py` |
| Application interactive | `app.py` |

## 🔮 9. Perspectives d'amélioration

Plusieurs améliorations peuvent être envisagées :

- Intégration de capteurs pour la collecte des données en temps réel.
- Amélioration des performances des modèles de Machine Learning.
- Développement de nouvelles méthodes de prédiction.
- Intégration d'une cartographie interactive des stations de surveillance.
- Mise en place d'un système de notification automatique.
- Extension de la plateforme à de nouvelles sources de données environnementales.

## 👨‍💻 10. Auteur et projet

**Nom du projet :** AquaGuard AI

**Domaine :** Intelligence artificielle et surveillance environnementale.

**Développeur :** Smail El Abidi

**GitHub :** [smailelabid09-cpu](https://github.com/smailelabid09-cpu)

---

*🌍 AquaGuard AI – L'intelligence artificielle au service de la surveillance et de la protection de la qualité de l'eau.* 💧
