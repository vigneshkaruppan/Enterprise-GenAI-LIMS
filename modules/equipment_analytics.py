import pandas as pd


def calculate_equipment_metrics(df):

    total_equipment = len(df)

    maintenance_count = (
        df["MaintenanceCount"].sum()
    )

    average_maintenance = (
        df["MaintenanceCount"].mean()
        if total_equipment > 0 else 0
    )

    return {
        "total_equipment": total_equipment,
        "maintenance_count": int(maintenance_count),
        "average_maintenance": round(
            average_maintenance, 2
        )
    }


def classify_maintenance_risk(row):

    if row["MaintenanceCount"] >= 5:
        return "High Risk"

    elif row["MaintenanceCount"] >= 3:
        return "Medium Risk"

    return "Low Risk"