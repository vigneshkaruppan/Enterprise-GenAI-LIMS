import pandas as pd


def check_missing_values(df):

    return df.isnull().sum()


def check_duplicates(df):

    return df.duplicated().sum()


def validate_sample_status(df):

    allowed_statuses = [
        "Collected",
        "Received",
        "Processing",
        "Completed",
        "Rejected"
    ]

    invalid = df[
        ~df["SampleStatus"].isin(allowed_statuses)
    ]

    return invalid


def validate_qc_status(df):

    allowed_statuses = ["Pass", "Fail"]

    invalid = df[
        ~df["QCStatus"].isin(allowed_statuses)
    ]

    return invalid


def generate_data_quality_report(df):

    report = {
        "Total Records": len(df),
        "Duplicate Records": int(check_duplicates(df)),
        "Missing Values": int(
            check_missing_values(df).sum()
        )
    }

    return report