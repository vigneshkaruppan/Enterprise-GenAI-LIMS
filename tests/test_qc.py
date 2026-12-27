import pandas as pd

from modules.qc_analytics import calculate_qc_metrics


def test_qc_metrics():

    df = pd.DataFrame({
        "QCStatus": [
            "Pass",
            "Pass",
            "Fail",
            "Pass"
        ]
    })

    result = calculate_qc_metrics(df)

    assert result["total"] == 4
    assert result["passed"] == 3
    assert result["failed"] == 1
    assert result["failure_rate"] == 25.0