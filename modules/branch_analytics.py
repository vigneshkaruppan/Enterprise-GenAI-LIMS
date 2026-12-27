import pandas as pd
import plotly.express as px


def calculate_branch_metrics(df):

    if df.empty:
        return {
            "total_samples": 0,
            "total_branches": 0
        }

    return {
        "total_samples": int(df["TotalSamples"].sum()),
        "total_branches": int(df["BranchName"].nunique())
    }


def create_branch_chart(df):

    fig = px.bar(
        df,
        x="BranchName",
        y="TotalSamples",
        title="Branch-wise Sample Volume",
        text_auto=True
    )

    return fig