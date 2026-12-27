import pandas as pd

from modules.data_validation import (
    generate_data_quality_report,
    validate_sample_status
)


def test_data_quality_report():

    df = pd.DataFrame({
        "SampleStatus": [
            "Collected",
            "Received",
            "Completed"
        ]
    })

    report = generate_data_quality_report(df)

    assert report["Total Records"] == 3
    assert report["Duplicate Records"] == 0
    assert report["Missing Values"] == 0


def test_invalid_sample_status():

    df = pd.DataFrame({
        "SampleStatus": [
            "Collected",
            "Invalid"
        ]
    })

    invalid = validate_sample_status(df)

    assert len(invalid) == 1