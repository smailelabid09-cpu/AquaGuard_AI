
import pandas as pd
import numpy as np

# =====================================================
# AQUAGUARD AI - CLASSIFICATION DE LA QUALITE DE L'EAU
# =====================================================

# Seuils provisoires de surveillance.
# Ils doivent être validés selon le contexte du cours d'eau.

RULES = {
    "PH": {
        "warning": lambda x: x < 6.5 or x > 8.5,
        "critical": lambda x: x < 6.0 or x > 9.0,
    },

    "TURBIDITÉ": {
        "warning": lambda x: x > 5,
        "critical": lambda x: x > 50,
    },

    "OXYGÈNE DISSOUS": {
        "warning": lambda x: x < 5,
        "critical": lambda x: x < 3,
    },

    "OXYGÈNE DISSOUS % SATURATION": {
        "warning": lambda x: x < 70 or x > 120,
        "critical": lambda x: x < 50 or x > 150,
    },

    "CONDUCTANCE SPÉCIFIQUE": {
        "warning": lambda x: x > 1500,
        "critical": lambda x: x > 2500,
    },
}

# La température est conservée dans les données,
# mais elle n'est pas classée ici : il faut un seuil
# adapté au cours d'eau et à la saison.


def classify_parameter(value, parameter):
    """Attribue un statut à une mesure."""

    if pd.isna(value):
        return "NON DISPONIBLE"

    rules = RULES.get(parameter)

    if rules is None:
        return "NON ÉVALUÉ"

    if rules["critical"](value):
        return "ALERTE"

    if rules["warning"](value):
        return "VIGILANCE"

    return "NORMAL"


def classify_dataframe(df):
    """Classe chaque observation selon les paramètres disponibles."""

    result = df.copy()

    evaluated_columns = []

    # Classification individuelle des paramètres
    for parameter in RULES:

        if parameter not in result.columns:
            continue

        status_column = f"STATUT_{parameter}"

        result[status_column] = result[parameter].apply(
            lambda value: classify_parameter(value, parameter)
        )

        evaluated_columns.append(status_column)

    if not evaluated_columns:
        raise ValueError(
            "Aucun paramètre reconnu pour la classification."
        )

    # Calcul du niveau global de vigilance
    def calculate_global_status(row):

        statuses = [
            row[col] for col in evaluated_columns
        ]

        if "ALERTE" in statuses:
            return "ALERTE"

        if "VIGILANCE" in statuses:
            return "VIGILANCE"

        if "NORMAL" in statuses:
            return "STABLE"

        return "DONNÉES INSUFFISANTES"

    result["NIVEAU_VIGILANCE"] = result.apply(
        calculate_global_status,
        axis=1
    )

    # Nombre de paramètres en vigilance ou en alerte
    result["NB_PARAMETRES_SURVEILLES"] = result[
        evaluated_columns
    ].apply(
        lambda row: sum(value == "VIGILANCE" for value in row),
        axis=1
    )

    result["NB_PARAMETRES_ALERTE"] = result[
        evaluated_columns
    ].apply(
        lambda row: sum(value == "ALERTE" for value in row),
        axis=1
    )

    # Explication des anomalies de seuil
    def get_reasons(row):

        reasons = []

        for parameter in RULES:

            status_column = f"STATUT_{parameter}"

            if status_column not in row.index:
                continue

            if row[status_column] in ["VIGILANCE", "ALERTE"]:
                reasons.append(
                    f"{parameter} : {row[status_column]}"
                )

        return " | ".join(reasons) if reasons else "Aucun dépassement"

    result["EXPLICATION_CLASSIFICATION"] = result.apply(
        get_reasons,
        axis=1
    )

    return result
