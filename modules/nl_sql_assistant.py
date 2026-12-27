import requests
import re

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2"


# Approved database tables
ALLOWED_TABLES = {
    "sample_collection",
    "branches",
    "departments",
    "test_orders",
    "lab_results",
    "qc_control",
    "sample_rejection",
    "test_master",
    "equipment",
    "equipment_maintenance"
}


def generate_sql(question):

    prompt = f"""
You are a Microsoft SQL Server query assistant.

Convert the user's question into one read-only SQL Server SELECT query.

Available tables and columns:

Sample_Collection:
SampleID, PatientID, BranchID, CollectionDateTime, CollectionStatus

Branches:
BranchID, BranchName

Departments:
DepartmentID, DepartmentName

Test_Orders:
OrderID, SampleID, TestID, OrderDateTime, OrderStatus

Lab_Results:
ResultID, OrderID, ResultDateTime, ResultValue

QC_Control:
QCID, TestID, QCDateTime, QCStatus

Sample_Rejection:
RejectionID, SampleID, RejectionReason, RejectionDateTime

Test_Master:
TestID, TestName, DepartmentID

Equipment:
EquipmentID, EquipmentName, EquipmentStatus

Equipment_Maintenance:
MaintenanceID, EquipmentID, MaintenanceDate, MaintenanceType

Rules:
1. Generate SQL Server syntax only.
2. Only generate SELECT statements.
3. Never generate INSERT, UPDATE, DELETE, DROP or ALTER.
4. Never use stored procedures.
5. Use only the supplied tables and columns.
6. Do not invent column names.
7. Return SQL only, without explanations or Markdown.

User question:
{question}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0
            }
        },
        timeout=180
    )

    response.raise_for_status()

    return response.json()["message"]["content"].strip()


def validate_sql(sql):

    # Remove Markdown formatting
    sql = re.sub(
        r"```(?:sql)?",
        "",
        sql,
        flags=re.IGNORECASE
    ).replace("```", "").strip()

    # Only one SELECT statement
    if not re.match(r"^SELECT\b", sql, re.IGNORECASE):
        raise ValueError("Only SELECT queries are allowed.")

    # Reject multiple statements and comments
    if ";" in sql or "--" in sql or "/*" in sql:
        raise ValueError("Multiple statements or SQL comments are not allowed.")

    # Reject dangerous SQL keywords
    forbidden = [
        "INSERT", "UPDATE", "DELETE", "DROP",
        "ALTER", "CREATE", "TRUNCATE", "EXEC",
        "EXECUTE", "MERGE", "GRANT", "REVOKE",
        "OPENROWSET", "OPENDATASOURCE"
    ]

    for keyword in forbidden:

        if re.search(
            rf"\b{keyword}\b",
            sql,
            re.IGNORECASE
        ):
            raise ValueError("Unsafe SQL keyword detected.")

    # Check referenced table names
    tables = re.findall(
        r"\b(?:FROM|JOIN)\s+([A-Za-z_][A-Za-z0-9_]*)",
        sql,
        re.IGNORECASE
    )

    if not tables:
        raise ValueError("No approved table reference found.")

    for table in tables:

        if table.lower() not in ALLOWED_TABLES:
            raise ValueError(
                f"Table not approved: {table}"
            )

    return sql