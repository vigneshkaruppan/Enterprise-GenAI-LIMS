from modules.database import get_connection


def log_activity(username, action, description, status="Success"):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO System_Audit_Logs
            (
                Username,
                ActionType,
                Description,
                Status
            )
            VALUES (?, ?, ?, ?)
        """, username, action, description, status)

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()