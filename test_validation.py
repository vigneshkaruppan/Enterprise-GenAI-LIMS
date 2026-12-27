import pandas as pd

from modules.data_validation import (
    generate_data_quality_report,
    validate_sample_status
)

sample_data = {
    "SampleStatus": [
        "Collected",
        "Received",
        "Completed",
        "Invalid",
        "Rejected"
    ]
}

df = pd.DataFrame(sample_data)

report = generate_data_quality_report(df)

print("DATA QUALITY REPORT")

for key, value in report.items():
    print(f"{key}: {value}")

invalid_records = validate_sample_status(df)

print("\nINVALID SAMPLE RECORDS")

print(invalid_records)