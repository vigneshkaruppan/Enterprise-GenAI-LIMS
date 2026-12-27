import pandas as pd

from modules.equipment_analytics import (
    calculate_equipment_metrics,
    classify_maintenance_risk
)


def test_equipment_metrics():

    df = pd.DataFrame({
        "MaintenanceCount": [2, 4, 5]
    })

    result = calculate_equipment_metrics(df)

    assert result["total_equipment"] == 3
    assert result["maintenance_count"] == 11


def test_maintenance_risk():

    row = {"MaintenanceCount": 6}

    result = classify_maintenance_risk(row)

    assert result == "High Risk"