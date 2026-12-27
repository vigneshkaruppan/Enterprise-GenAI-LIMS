from modules.auth import (
    hash_password,
    verify_password
)

password = "LabAdmin@2026"

hashed = hash_password(password)

print("Password hashed successfully!")

print("Password verification:")

print(
    verify_password(
        password,
        hashed
    )
)