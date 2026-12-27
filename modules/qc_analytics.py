import pandas as pd
import plotly.express as px


def calculate_qc_metrics(df):

    total = len(df)

    passed = (
        df["QCStatus"].astype(str).str.lower() == "pass"
    ).sum()

    failed = (
        df["QCStatus"].astype(str).str.lower() == "fail"
    ).sum()

    failure_rate = (
        (failed / total) * 100 if total > 0 else 0
    )

    return {
        "total": total,
        "passed": int(passed),
        "failed": int(failed),
        "failure_rate": round(failure_rate, 2)
    }


def create_qc_chart(df):

    fig = px.histogram(
        df,
        x="QCStatus",
        color="QCStatus",
        title="QC Pass vs Fail Distribution",
        text_auto=True
    )

    return fig