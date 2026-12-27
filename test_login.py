from modules.user_manager import authenticate_user

username = "admin"

password = "ChangeThisAdmin@2026"

user = authenticate_user(
    username,
    password
)

if user:

    print("LOGIN SUCCESSFUL")

    print("Welcome:", user["fullname"])

    print("Role:", user["role"])

else:

    print("Invalid username or password")