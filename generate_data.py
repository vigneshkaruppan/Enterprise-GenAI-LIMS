import pyodbc
import random
from faker import Faker
from datetime import datetime, timedelta

fake = Faker("en_IN")
random.seed(42)

# SQL SERVER CONNECTION

SERVER = r".\SQLEXPRESS"
DATABASE = "EnterpriseLIMS"

connection_string = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    "Trusted_Connection=yes;"
)

conn = pyodbc.connect(connection_string)
cursor = conn.cursor()

cursor.fast_executemany = True

print("Connected to EnterpriseLIMS")

# BATCH INSERT FUNCTION

def insert_data(sql, records, batch_size=5000):

    total = len(records)

    for start in range(0, total, batch_size):

        batch = records[start:start + batch_size]

        cursor.executemany(sql, batch)
        conn.commit()

        print(f"Inserted {min(start + batch_size, total):,}/{total:,}")

    print("Insertion completed!\n")


# 1. DEPARTMENTS

departments = [
    ("Biochemistry",),
    ("Hematology",),
    ("Microbiology",),
    ("Histopathology",),
    ("Immunology",),
    ("Clinical Pathology",),
    ("Molecular Diagnostics",),
    ("Serology",)
]

insert_data(
    "INSERT INTO Departments (DepartmentName) VALUES (?)",
    departments
)


# 2. BRANCHES

cities = [
    "Chennai", "Coimbatore", "Madurai", "Salem",
    "Trichy", "Erode", "Namakkal", "Tirunelveli",
    "Vellore", "Kanchipuram", "Tiruppur",
    "Thanjavur", "Dindigul", "Karur", "Kallakurichi",
    "Bengaluru", "Hyderabad", "Kochi", "Pune",
    "Mumbai", "Delhi", "Kolkata", "Mysuru",
    "Nagercoil", "Cuddalore"
]

branches = [
    (f"Diagnostic Branch {i+1}", cities[i], "India")
    for i in range(25)
]

insert_data(
    """
    INSERT INTO Branches
    (BranchName, City, State)
    VALUES (?, ?, ?)
    """,
    branches
)


# 3. PATIENTS

patients = []

for i in range(25000):

    patients.append((
        f"PAT{i+1:06d}",
        fake.name(),
        random.choice(["Male", "Female", "Other"]),
        fake.date_of_birth(minimum_age=1, maximum_age=90),
        random.choice(cities),
        datetime.now() - timedelta(days=random.randint(1, 730))
    ))

insert_data(
    """
    INSERT INTO Patients
    (PatientCode, PatientName, Gender, DateOfBirth,
     City, RegistrationDate)
    VALUES (?, ?, ?, ?, ?, ?)
    """,
    patients
)


# 4. DOCTORS

doctors = []

for i in range(500):

    doctors.append((
        fake.name(),
        random.choice([
            "General Medicine",
            "Cardiology",
            "Pediatrics",
            "Nephrology",
            "Endocrinology"
        ]),
        random.randint(1, 25)
    ))

insert_data(
    """
    INSERT INTO Doctors
    (DoctorName, Specialization, BranchID)
    VALUES (?, ?, ?)
    """,
    doctors
)


# 5. TEST MASTER

test_names = [
    "CBC", "Hemoglobin", "Platelet Count",
    "WBC Count", "RBC Count", "ESR",
    "Fasting Glucose", "Postprandial Glucose",
    "HbA1c", "Lipid Profile", "Liver Function Test",
    "Kidney Function Test", "Creatinine",
    "Urea", "Bilirubin", "SGOT",
    "SGPT", "TSH", "T3", "T4",
    "Urine Routine", "Urine Culture",
    "Blood Culture", "CRP", "Vitamin D",
    "Vitamin B12", "Calcium", "Electrolytes",
    "PT", "INR"
]

tests = []

for i in range(150):

    name = test_names[i % len(test_names)]

    department = (i % 8) + 1

    tests.append((
        f"{name} - Profile {i+1}",
        department,
        random.choice([
            "Blood", "Serum", "Plasma", "Urine"
        ]),
        "Refer to approved laboratory reference interval",
        random.choice([4, 6, 12, 24, 48]),
        random.choice([100, 150, 200, 250, 350, 500])
    ))

insert_data(
    """
    INSERT INTO Test_Master
    (TestName, DepartmentID, SampleType,
     ReferenceRange, TargetTATHours, TestPrice)
    VALUES (?, ?, ?, ?, ?, ?)
    """,
    tests
)


# 6. EQUIPMENT

equipment = []

for i in range(300):

    equipment.append((
        f"Analyzer {i+1}",
        random.choice([
            "Roche", "Abbott", "Beckman Coulter",
            "Siemens", "Sysmex"
        ]),
        random.randint(1, 8),
        fake.date_between(start_date="-5y", end_date="today"),
        random.choice(["Active", "Active", "Maintenance"])
    ))

insert_data(
    """
    INSERT INTO Equipment
    (EquipmentName, Manufacturer, DepartmentID,
     InstallationDate, EquipmentStatus)
    VALUES (?, ?, ?, ?, ?)
    """,
    equipment
)


# 7. SAMPLE COLLECTION

samples = []

for i in range(100000):

    samples.append((
        f"SMP{i+1:08d}",
        random.randint(1, 25000),
        random.randint(1, 25),
        datetime.now() - timedelta(
            days=random.randint(0, 365),
            hours=random.randint(0, 23)
        ),
        random.choice([
            "Blood", "Serum", "Plasma", "Urine"
        ]),
        random.choice([
            "Collected", "Received", "Processing",
            "Completed", "Rejected"
        ])
    ))

insert_data(
    """
    INSERT INTO Sample_Collection
    (SampleCode, PatientID, BranchID,
     CollectionDateTime, SampleType, CollectionStatus)
    VALUES (?, ?, ?, ?, ?, ?)
    """,
    samples
)


# 8. SAMPLE TRACKING

tracking = []

for i in range(100000):

    for status in ["Received", "Processing"]:

        tracking.append((
            i + 1,
            status,
            random.choice(cities),
            datetime.now() - timedelta(
                days=random.randint(0, 30)
            )
        ))

insert_data(
    """
    INSERT INTO Sample_Tracking
    (SampleID, Status, Location, StatusDateTime)
    VALUES (?, ?, ?, ?)
    """,
    tracking
)


# 9. TEST ORDERS

orders = []

for i in range(150000):

    orders.append((
        random.randint(1, 100000),
        random.randint(1, 150),
        random.randint(1, 500),
        datetime.now() - timedelta(
            days=random.randint(0, 365)
        ),
        random.choice([
            "Pending", "Processing", "Completed"
        ])
    ))

insert_data(
    """
    INSERT INTO Test_Orders
    (SampleID, TestID, DoctorID, OrderDateTime, OrderStatus)
    VALUES (?, ?, ?, ?, ?)
    """,
    orders
)


# 10. LAB RESULTS

results = []

for i in range(150000):

    results.append((
        i + 1,
        round(random.uniform(1, 200), 3),
        random.choice([
            "mg/dL", "g/dL", "mmol/L", "U/L"
        ]),
        datetime.now() - timedelta(
            days=random.randint(0, 365)
        ),
        random.choice([
            "Pending Verification", "Verified"
        ])
    ))

insert_data(
    """
    INSERT INTO Lab_Results
    (OrderID, ResultValue, ResultUnit,
     ResultDateTime, VerificationStatus)
    VALUES (?, ?, ?, ?, ?)
    """,
    results
)


# 11. QC CONTROL

qc_records = []

for i in range(20000):

    qc_records.append((
        random.randint(1, 150),
        random.randint(1, 300),
        datetime.now() - timedelta(
            days=random.randint(0, 365)
        ),
        random.choice(["Level 1", "Level 2"]),
        round(random.uniform(50, 150), 3),
        random.choices(
            ["PASS", "FAIL"],
            weights=[95, 5]
        )[0]
    ))

insert_data(
    """
    INSERT INTO QC_Control
    (TestID, EquipmentID, QCDateTime,
     ControlLevel, QCValue, QCStatus)
    VALUES (?, ?, ?, ?, ?, ?)
    """,
    qc_records
)


# 12. EQUIPMENT MAINTENANCE

maintenance = []

for i in range(5000):

    maintenance.append((
        random.randint(1, 300),
        fake.date_between(start_date="-2y", end_date="today"),
        random.choice([
            "Preventive", "Corrective", "Calibration"
        ]),
        random.choice(["Completed", "Pending"])
    ))

insert_data(
    """
    INSERT INTO Equipment_Maintenance
    (EquipmentID, MaintenanceDate,
     MaintenanceType, MaintenanceStatus)
    VALUES (?, ?, ?, ?)
    """,
    maintenance
)


# 13. SAMPLE REJECTION

rejections = []

for i in range(5000):

    rejections.append((
        random.randint(1, 100000),
        random.choice([
            "Hemolysed sample",
            "Insufficient volume",
            "Clotted sample",
            "Incorrect container",
            "Improper labeling"
        ]),
        datetime.now() - timedelta(
            days=random.randint(0, 365)
        )
    ))

insert_data(
    """
    INSERT INTO Sample_Rejection
    (SampleID, RejectionReason, RejectionDateTime)
    VALUES (?, ?, ?)
    """,
    rejections
)


# 14. EMPLOYEES

employees = []

for i in range(500):

    employees.append((
        fake.name(),
        random.choice([
            "Lab Technician",
            "Lab Manager",
            "Quality Officer",
            "Phlebotomist",
            "Data Analyst"
        ]),
        random.randint(1, 8),
        random.randint(1, 25)
    ))

insert_data(
    """
    INSERT INTO Employees
    (EmployeeName, Role, DepartmentID, BranchID)
    VALUES (?, ?, ?, ?)
    """,
    employees
)


# 15. AUDIT LOGS

audit = []

for i in range(100000):

    audit.append((
        random.randint(1, 500),
        random.choice([
            "LOGIN",
            "VIEW_SAMPLE",
            "UPDATE_SAMPLE",
            "VIEW_RESULT",
            "GENERATE_REPORT"
        ]),
        random.choice([
            "Patients",
            "Sample_Collection",
            "Lab_Results",
            "Test_Orders"
        ]),
        datetime.now() - timedelta(
            days=random.randint(0, 365)
        )
    ))

insert_data(
    """
    INSERT INTO Audit_Logs
    (EmployeeID, ActionType, TableName, ActionDateTime)
    VALUES (?, ?, ?, ?)
    """,
    audit
)


print("\n================================")
print("ENTERPRISE LIMS DATA GENERATION")
print("COMPLETED SUCCESSFULLY")
print("================================")

cursor.close()
conn.close()