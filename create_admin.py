from modules.user_manager import create_user

success, message = create_user(
    username="admin",
    password="ChangeThisAdmin@2026",
    fullname="System Administrator",
    role="Admin"
)


success, message = create_user(
    username="qc_officer",
    password="ChangeQC@2026",
    fullname="Quality Control Officer",
    role="QC Officer"
)


success, message = create_user(
    username="lab_manager",
    password="ChangeManager@2026",
    fullname="Laboratory Manager",
    role="Lab Manager"
) 


success, message = create_user(
    username="lab_tech",
    password="ChangeTech@2026",
    fullname="Laboratory Technician",
    role="Lab Technician"
)



success, message = create_user(
    username="viewer_user",
    password="ChangeViewer@2026",
    fullname="System Viewer",
    role="Viewer"
)

print(message)