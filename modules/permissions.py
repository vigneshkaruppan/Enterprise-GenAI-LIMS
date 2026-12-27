# ======================================
# ROLE-BASED ACCESS CONTROL
# ======================================

ROLE_PERMISSIONS = {

    "Admin": [
        "dashboard",
        "lab_operations",
        "quality_control",
        "ai_reports",
        "sop_assistant",
        "sql_assistant",
        "user_management"
    ],

    "Lab Manager": [
        "dashboard",
        "lab_operations",
        "quality_control",
        "ai_reports",
        "sop_assistant"
    ],

    "Lab Technician": [
        "lab_operations",
        "sop_assistant"
    ],

    "QC Officer": [
        "quality_control",
        "sop_assistant"
    ],

    "Viewer": [
        "dashboard"
    ]
}


def has_permission(role, feature):

    permissions = ROLE_PERMISSIONS.get(
        role,
        []
    )

    return feature in permissions


def get_user_permissions(role):

    return ROLE_PERMISSIONS.get(
        role,
        []
    )