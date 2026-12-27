import streamlit as st
import pandas as pd
import pyodbc
import plotly.express as px
import time
from modules.ai_validation import validate_ai_response
from ai_assistant import generate_ai_summary
from modules.rag_assistant import (
    index_documents,
    ask_sop_assistant
)
from modules.management_report import generate_management_report
from modules.nl_sql_assistant import (
    generate_sql,
    validate_sql
)
from modules.user_manager import (
    authenticate_user,
    create_user,
    list_users,
    set_user_active
)

from modules.permissions import (
    get_user_permissions,
    has_permission,
    ROLE_PERMISSIONS
)
from modules.audit_logger import log_activity
from modules.qc_analytics import (
    calculate_qc_metrics,
    create_qc_chart
)
from modules.branch_analytics import (
    calculate_branch_metrics,
    create_branch_chart
)
from modules.analytics_dashboard import show_analytics_dashboard
from modules.error_handler import log_error
from modules.data_validation import generate_data_quality_report
# ======================================
# ENTERPRISE LIMS LOGIN SYSTEM
# ======================================

st.title("🏥 Enterprise GenAI-LIMS")

st.caption(
    "Intelligent Diagnostic Laboratory Management System"
)

# Initialize session
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user" not in st.session_state:
    st.session_state.user = None


# Login page
if not st.session_state.authenticated:

    st.subheader("🔐 User Login")

    with st.form("login_form"):

        username = st.text_input(
            "Username"
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        login_button = st.form_submit_button(
            "Login"
        )
        if login_button:
            user = authenticate_user(
                username,
                password
            )

            if user:
            
                        log_activity(
                            user["username"],
                            "LOGIN",
                            "User logged into Enterprise GenAI-LIMS"
                        )
            
                        st.session_state.authenticated = True
                        st.session_state.user = user
                        st.session_state.login_time = time.time()
            
                        st.success("Login successful!")
                        st.rerun()
            
            else:
            
                        log_activity(
                            username,
                            "LOGIN_FAILED",
                            "Invalid login attempt",
                            "Failed"
                        )

            st.error("Invalid username or password.")

    st.stop()


# ======================================
# SESSION TIMEOUT CHECK (30 MINUTES)
# ======================================
SESSION_TIMEOUT = 1800  # 30 minutes

if st.session_state.authenticated and "login_time" in st.session_state:

    elapsed = time.time() - st.session_state.login_time

    if elapsed > SESSION_TIMEOUT:

        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.pop("login_time", None)

        st.warning("Session expired. Please log in again.")
        st.rerun()

    

    
            
                       
    
                
                   
    

   
     
          

  
   

   
# ======================================
# ENTERPRISE GENAI-LIMS SIDEBAR NAVIGATION
# ======================================
user = st.session_state.user
user_role = user["role"]
user_permissions = get_user_permissions(user_role)

with st.sidebar:
    # Branding Header + Green "Online" Pill Badge
    st.markdown(
        """
        <div style="padding: 8px 4px 14px 4px; border-bottom: 1px solid #26354D; margin-bottom: 14px;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div style="font-size: 20px; font-weight: 700; color: #F8FAFC; line-height: 1.25;">
                    🧪 Enterprise<br>GenAI-LIMS
                </div>
                <span style="
                    background-color: rgba(34, 197, 94, 0.15);
                    color: #4ADE80;
                    border: 1px solid rgba(34, 197, 94, 0.4);
                    padding: 3px 10px;
                    border-radius: 12px;
                    font-size: 12px;
                    font-weight: 600;
                ">Online</span>
            </div>
            <p style="color: #94A3B8; font-size: 12px; margin-top: 8px; margin-bottom: 0;">
                Intelligent Diagnostic Laboratory Management System
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # MAIN NAVIGATION Menu (Filtered by Role Permissions)
    st.markdown(
        "<div style='color:#94A3B8; font-size:11px; font-weight:700; letter-spacing:1.2px; margin-bottom:8px;'>MAIN NAVIGATION</div>",
        unsafe_allow_html=True
    )

    nav_items = []
    if has_permission(user_role, "dashboard"):
        nav_items.extend([
            "⊞  Executive Dashboard",
            "📊  Branch Analytics"
        ])
    if has_permission(user_role, "lab_operations"):
        nav_items.extend([
            "⚗️  Laboratory Operations",
            "🧪  Sample Management",
            "⏱️  TAT Monitoring"
        ])
    if has_permission(user_role, "quality_control"):
        nav_items.append("✅  Quality Control")
    if has_permission(user_role, "ai_reports"):
        nav_items.extend([
            "🧬  AI Predictions",
            "🤖  GenAI Assistant"
        ])
    if has_permission(user_role, "sop_assistant"):
        nav_items.append("📖  RAG Knowledge Assistant")
    if has_permission(user_role, "sql_assistant"):
        nav_items.append("🗄️  Natural Language SQL")

    if user_role.lower() == "admin":
        nav_items.extend([
            "📋  Reports & Audit Logs",
            "👥  User Management"
        ])

    selected_nav = st.radio(
        "MAIN NAVIGATION",
        nav_items,
        label_visibility="collapsed"
    )

    st.divider()
    st.caption(f"👤 **{user['fullname']}** (`{user_role}`)")

    if st.button("🚪 Logout", use_container_width=True):
        log_activity(
            user["username"],
            "LOGOUT",
            "User logged out of the system"
        )
        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.pop("login_time", None)
        st.rerun()

st.divider()

if has_permission(user_role, "dashboard"):
    try:

       show_analytics_dashboard()

    except Exception as e:
        log_error("ANALYTICS_DASHBOARD_ERROR",str(e))
        st.error(
               "Unable to load the analytics dashboard. "
               "Please contact the system administrator."
        ) 

   

    































# DATABASE CONNECTION


def get_connection():

    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        r"SERVER=.\SQLEXPRESS;"
        "DATABASE=EnterpriseLIMS;"
        "Trusted_Connection=yes;"
    )

    return conn


@st.cache_data(ttl=60)
def load_data(query):

    conn = get_connection()
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

    
    
st.title("🧪 Enterprise GenAI-LIMS")

st.subheader(
    "AI-Powered Diagnostic Laboratory Management System"
)

st.caption(
    "Laboratory Operations | Quality Control | "
    "Turnaround Time | AI Analytics"
)

st.divider()
if has_permission(user_role, "lab_operations"):
    st.subheader("🔍 Laboratory Data Quality Monitoring")
sample_df = load_data("SELECT* FROM Sample_Collection")    

if not sample_df.empty:

    quality_report = generate_data_quality_report(
        sample_df
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Records",
        quality_report["Total Records"]
    )

    col2.metric(
        "Duplicate Records",
        quality_report["Duplicate Records"]
    )

    col3.metric(
        "Missing Values",
        quality_report["Missing Values"]
    )

else:
    st.info("No sample records available.")


st.divider()

st.subheader("🏥 Branch Performance Analytics")

branch_df = load_data("""
    SELECT
        b.BranchName,
        COUNT(*) AS TotalSamples
    FROM Sample_Collection sc
    INNER JOIN Branches b
        ON sc.BranchID = b.BranchID
    GROUP BY b.BranchName
""")

if not branch_df.empty:

    metrics = calculate_branch_metrics(branch_df)

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Samples",
        metrics["total_samples"]
    )

    col2.metric(
        "Total Branches",
        metrics["total_branches"]
    )
    fig_branch = px.bar(
        branch_df,
        x="BranchName",
        y="TotalSamples",
        title="Samples Collected by Branch"
    )

    st.plotly_chart(
        fig_branch, use_container_width=True,
        key="branch_perf_chart"
        
    )

st.divider()
if has_permission(user_role, "quality_control"):
    st.subheader("🧪 Advanced QC Analytics")

qc_df = load_data(
    "SELECT * FROM QC_Control"
)

if not qc_df.empty:

    metrics = calculate_qc_metrics(qc_df)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total QC", metrics["total"])
    col2.metric("Passed", metrics["passed"])
    col3.metric("Failed", metrics["failed"])
    col4.metric(
        "Failure Rate",
        f'{metrics["failure_rate"]}%'
    )

    st.plotly_chart(
        create_qc_chart(qc_df),
        use_container_width=True
    )

else:
    st.info("No QC records available.")



st.divider()

st.header("⚠️ Sample Rejection Analysis")

rejection_data = load_data("""
SELECT
    RejectionReason,
    COUNT(*) AS TotalRejections

FROM Sample_Rejection

GROUP BY RejectionReason

ORDER BY TotalRejections DESC
""")

fig = px.pie(
    rejection_data,
    names="RejectionReason",
    values="TotalRejections",
    title="Sample Rejection Distribution"
)

st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    rejection_data,
    use_container_width=True
)

st.divider()

st.header("⏱️ Turnaround Time Monitoring")

tat_data = load_data("""
SELECT
    T.TestName,

    COUNT(*) AS TotalTests,

    AVG(
        DATEDIFF(
            MINUTE,
            O.OrderDateTime,
            R.ResultDateTime
        ) / 60.0
    ) AS AverageTAT,

    T.TargetTATHours

FROM Test_Orders O

JOIN Test_Master T
ON O.TestID = T.TestID

JOIN Lab_Results R
ON O.OrderID = R.OrderID

WHERE R.ResultDateTime >= O.OrderDateTime

GROUP BY
    T.TestName,
    T.TargetTATHours
""")

fig = px.bar(
    tat_data,
    x="TestName",
    y="AverageTAT",
    title="Average Test Turnaround Time"
)

st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    tat_data,
    use_container_width=True
)

st.divider()

st.header("📋 Recent Laboratory Samples")

recent_data = load_data("""
SELECT TOP 100
    SampleCode,
    SampleType,
    CollectionDateTime,
    CollectionStatus

FROM Sample_Collection

ORDER BY SampleID DESC
""")

st.dataframe(
    recent_data,
    use_container_width=True
)

st.download_button(
    label="📥 Download Sample Data",
    data=recent_data.to_csv(index=False),
    file_name="laboratory_samples.csv",
    mime="text/csv"
)

st.divider()
if has_permission(user_role, "ai_reports"):

    st.header("📈 AI Management Reports")

    # Keep your existing management reporting code here

st.header("🤖 AI Laboratory Assistant")

st.write(
    "Generate AI-powered insights from "
    "laboratory operational data."
)


# LABORATORY SUMMARY

ai_samples = load_data("""

SELECT

    COUNT(*) AS TotalSamples,

    SUM(CASE
        WHEN CollectionStatus = 'Completed'
        THEN 1 ELSE 0
    END) AS CompletedSamples,

    SUM(CASE
        WHEN CollectionStatus = 'Processing'
        THEN 1 ELSE 0
    END) AS ProcessingSamples,

    SUM(CASE
        WHEN CollectionStatus = 'Rejected'
        THEN 1 ELSE 0
    END) AS RejectedSamples

FROM Sample_Collection

""")


# QC SUMMARY

ai_qc = load_data("""

SELECT

    COUNT(*) AS TotalQC,

    SUM(CASE
        WHEN QCStatus = 'PASS'
        THEN 1 ELSE 0
    END) AS PassedQC,

    SUM(CASE
        WHEN QCStatus = 'FAIL'
        THEN 1 ELSE 0
    END) AS FailedQC

FROM QC_Control

""")


# REJECTION SUMMARY

ai_rejections = load_data("""

SELECT

    RejectionReason,

    COUNT(*) AS TotalRejections

FROM Sample_Rejection

GROUP BY RejectionReason

ORDER BY TotalRejections DESC

""")

laboratory_data = {

    "sample_summary":
        ai_samples.to_dict(orient="records"),

    "quality_control":
        ai_qc.to_dict(orient="records"),

    "sample_rejections":
        ai_rejections.to_dict(orient="records")

}

if st.button("🤖 Generate AI Laboratory Summary"):

    with st.spinner(
        "AI is analyzing laboratory information..."
    ):

        ai_response = generate_ai_summary(
            laboratory_data
        )

    st.subheader("Generative AI Summary")

    st.markdown(ai_response)
    st.divider()
    
    if has_permission(user_role, "sop_assistant"):

       st.header("📚 AI Laboratory SOP Assistant")

    # Keep your existing RAG assistant code here

st.header("📚 AI Laboratory SOP Assistant")

st.write(
    "Ask questions about laboratory procedures "
    "using uploaded SOP documents."
)

if st.button("📥 Index SOP Documents"):

    with st.spinner("Processing SOP documents..."):

        result = index_documents()

    st.success(result)


user_question = st.text_input(
    "Ask your laboratory SOP question:"
)

if st.button("🤖 Ask AI SOP Assistant"):

    if user_question.strip():

        with st.spinner("Searching SOP documents..."):
          result = ask_sop_assistant(user_question)

          answer = result["answer"]
          sources = result["sources"]

        validation = validate_ai_response(
            answer,
                sources
            )

        if validation["valid"]:

           st.success(validation["message"])

           st.subheader("🤖 AI Answer")
           st.write(answer)

           st.subheader("📚 Supporting Documents")

        for source in sources:
           st.write(source)

        else:

           st.warning(validation["message"])
st.divider()
st.subheader("👨‍⚕️ Human Review")

review_status = st.radio(
    "Review AI-generated information",
    [
        "Pending Review",
        "Reviewed",
        "Requires Correction"
    ]
)

review_comments = st.text_area(
    "Reviewer Comments"
)

if st.button("Submit Review"):

    st.success(
        f"Review status: {review_status}"
    )  



            
        # ======================================
# AI MANAGEMENT REPORTING
# ======================================

st.divider()

st.header("📊 AI Laboratory Management Reporting")

st.write(
    "Generate AI-powered operational insights "
    "for laboratory management."
)

# Sample analytics

report_samples = load_data("""
SELECT
    COUNT(*) AS TotalSamples,
    SUM(CASE WHEN CollectionStatus = 'Completed' THEN 1 ELSE 0 END)
        AS CompletedSamples,
    SUM(CASE WHEN CollectionStatus = 'Processing' THEN 1 ELSE 0 END)
        AS ProcessingSamples,
    SUM(CASE WHEN CollectionStatus = 'Rejected' THEN 1 ELSE 0 END)
        AS RejectedSamples
FROM Sample_Collection
""")

# Quality control analytics

report_qc = load_data("""
SELECT
    COUNT(*) AS TotalQC,
    SUM(CASE WHEN QCStatus = 'PASS' THEN 1 ELSE 0 END)
        AS PassedQC,
    SUM(CASE WHEN QCStatus = 'FAIL' THEN 1 ELSE 0 END)
        AS FailedQC
FROM QC_Control
""")

# Branch analytics

report_branch = load_data("""
SELECT
    B.BranchName,
    COUNT(S.SampleID) AS TotalSamples
FROM Branches B
LEFT JOIN Sample_Collection S
    ON B.BranchID = S.BranchID
GROUP BY B.BranchName
ORDER BY TotalSamples DESC
""")

# TAT analytics

report_tat = load_data("""
SELECT
    COUNT(*) AS TotalCompletedOrders,
    AVG(
        CAST(
            DATEDIFF(
                MINUTE,
                O.OrderDateTime,
                R.ResultDateTime
            ) AS FLOAT
        ) / 60.0
    ) AS AverageTATHours
FROM Test_Orders O
INNER JOIN Lab_Results R
    ON O.OrderID = R.OrderID
WHERE R.ResultDateTime >= O.OrderDateTime
""")

# Prepare management data

management_data = {
    "sample_performance":
        report_samples.to_dict(orient="records"),

    "quality_control":
        report_qc.to_dict(orient="records"),

    "branch_performance":
        report_branch.to_dict(orient="records"),

    "turnaround_time":
        report_tat.to_dict(orient="records")
}

# Generate report

if st.button("📊 Generate AI Management Report"):

    with st.spinner("Analyzing laboratory operations..."):

        report = generate_management_report(
            management_data
        )

    st.subheader("Generative AI Management Report")

    st.markdown(report)

    st.info(
        "This report uses synthetic operational data. "
        "Human verification is required."
    )

    # ======================================
# AI NATURAL LANGUAGE SQL ASSISTANT
# ======================================

st.divider()
if has_permission(user_role, "sql_assistant"):

    st.header("🧠 AI SQL Assistant")

    # Keep your existing SQL assistant code here

st.header("🧠 AI Natural Language SQL Assistant")

st.write(
    "Ask questions about laboratory operations "
    "using simple English."
)

sql_question = st.text_input(
    "Enter your question:",
    placeholder="Which branch has the highest sample workload?"
)

if st.button("Generate SQL Query"):

    if sql_question.strip():

        try:

            with st.spinner("Generating SQL query..."):

                generated_sql = generate_sql(
                    sql_question
                )

                safe_sql = validate_sql(
                    generated_sql
                )

            st.subheader("Generated SQL Query")

            st.code(safe_sql, language="sql")

            if st.checkbox(
                "I want to execute this read-only query"
            ):

                with st.spinner("Executing SQL query..."):

                    query_results = load_data(
                        safe_sql
                    )

                st.subheader("Query Results")

                st.dataframe(
                    query_results,
                    use_container_width=True
                )

        except Exception as error:

            st.error(
                f"Query Assistant Error: {error}"
            )

    else:

        st.warning("Please enter a question.")


if has_permission(user_role, "user_management"):

    st.header("📋 System Audit Logs")

    conn = get_connection()

    audit_df = pd.read_sql("""
        SELECT TOP 500
            AuditID,
            Username,
            ActionType,
            Description,
            ActionTime,
            Status
        FROM System_Audit_Logs
        ORDER BY ActionTime DESC
    """, conn)

    conn.close()

    st.dataframe(
        audit_df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Audit Logs",
        data=audit_df.to_csv(index=False),
        file_name="EnterpriseLIMS_Audit_Logs.csv",
        mime="text/csv"
    )

    st.divider()

    st.subheader("Registered Users")

    users = list_users()

    if users:
        import pandas as pd

        user_df = pd.DataFrame(users)

        st.dataframe(
            user_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No users registered.")

    st.divider()

    st.subheader("Activate / Deactivate Account")

    if users:

        selected_user = st.selectbox(
            "Select User",
            users,
            format_func=lambda x: (
                f"{x['Username']} - {x['Role']}"
            )
        )

        new_status = st.selectbox(
            "Account Status",
            ["Active", "Inactive"]
        )

        if st.button("Update Account Status"):

            # Prevent an administrator from deactivating their own account.
            if selected_user["Username"] == user["username"] and new_status == "Inactive":
                st.error("You cannot deactivate your own account.")

            else:
                updated = set_user_active(
                    selected_user["UserID"],
                    new_status == "Active"
                )

                if updated:
                    st.success("Account status updated.")
                    st.rerun()
                else:
                    st.warning("No account was updated.")
          