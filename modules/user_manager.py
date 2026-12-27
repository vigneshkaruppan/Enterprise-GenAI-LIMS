from modules.database import get_connection
from modules.auth import hash_password, verify_password


def create_user(username, password, fullname, role):

    conn = get_connection()
    cursor = conn.cursor()

    password_hash = hash_password(password)

    try:

        cursor.execute(
            """
            INSERT INTO Users
            (
                Username,
                PasswordHash,
                FullName,
                UserRole
            )
            VALUES (?, ?, ?, ?)
            """,
            username,
            password_hash,
            fullname,
            role
        )

        conn.commit()

        return True, "User created successfully."

    except Exception as error:

        conn.rollback()

        return False, str(error)

    finally:

        cursor.close()
        conn.close()


def authenticate_user(username, password):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute(
            """
            SELECT Username, PasswordHash, FullName, UserRole
            FROM Users
            WHERE Username = ?
            AND IsActive = 1
            """,
            username
        )

        user = cursor.fetchone()

        if user is None:

            return None

        stored_hash = user.PasswordHash

        if verify_password(password, stored_hash):

            return {
                "username": user.Username,
                "fullname": user.FullName,
                "role": user.UserRole
            }

        return None

    finally:

        cursor.close()
        conn.close()

def list_users():
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT UserID, Username, FullName,
                   UserRole, IsActive, CreatedAt
            FROM Users
            ORDER BY UserID DESC
        """)

        rows = cursor.fetchall()

        users = []

        for row in rows:
            users.append({
                "UserID": row.UserID,
                "Username": row.Username,
                "FullName": row.FullName,
                "Role": row.UserRole,
                "Active": bool(row.IsActive),
                "CreatedAt": row.CreatedAt
            })

        return users

    finally:
        cursor.close()
        conn.close()
                
def set_user_active(user_id, is_active):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE Users
            SET IsActive = ?
            WHERE UserID = ?
        """, is_active, user_id)

        conn.commit()

        return cursor.rowcount > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()