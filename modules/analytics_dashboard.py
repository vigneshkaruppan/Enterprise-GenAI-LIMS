import streamlit as st
import pandas as pd
import plotly.express as px

from modules.database import get_connection
from modules.error_handler import log_error


@st.cache_data(ttl=60)
def load_analytics_data(query):

    conn = None

    try:

        conn = get_connection()

        df = pd.read_sql(query, conn)

        return df

    except Exception:

        log_error("Analytics data loading failed")

        raise

    finally:

        if conn is not None:
            conn.close()


def show_analytics_dashboard():

    st.title("📊 Enterprise Laboratory Analytics")

    st.caption(
        "Operational analytics and decision-support dashboard"
    )

    st.divider()

    # Branch performance
    branch_query = """
        SELECT
            b.BranchName,
            COUNT(*) AS TotalSamples
        FROM Sample_Collection sc
        INNER JOIN Branches b
            ON sc.BranchID = b.BranchID
        GROUP BY b.BranchName
    """

    branch_df = load_analytics_data(branch_query)

    if not branch_df.empty:

        total_samples = int(
            branch_df["TotalSamples"].sum()
        )

        total_branches = int(
            branch_df["BranchName"].nunique()
        )

        col1, col2 = st.columns(2)

        col1.metric("Total Samples", total_samples)

        col2.metric("Total Branches", total_branches)

        fig = px.bar(
            branch_df,
            x="BranchName",
            y="TotalSamples",
            title="Branch-wise Sample Volume",
            text_auto=True
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("No branch data available.")

    st.divider()

    # QC performance
    st.subheader("🧪 Quality Control Performance")

    qc_query = """
        SELECT
            QCStatus,
            COUNT(*) AS TotalRecords
        FROM QC_Control
        GROUP BY QCStatus
    """

    qc_df = load_analytics_data(qc_query)

    if not qc_df.empty:

        fig = px.pie(
            qc_df,
            names="QCStatus",
            values="TotalRecords",
            title="QC Pass vs Fail"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("No QC records available.")