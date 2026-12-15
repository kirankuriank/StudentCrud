from database import *
from auth import *
from getpass import getpass
from validators import *


def registerUser():
    name = input("Enter name: ").strip()
    if not validateLen(name):
        print("Invalid name")
        return
    email = input("Enter email: ").strip().lower()
    if not validateEmail(email):
        print("Invalid email")
        return
    if(checkWhetherEmailExist(email)):
        print("Already exist email id ,please try with different email")
        return
    password = getpass("Enter password: ")
    if not validatePassword(password):
        return

    confirmPassword = getpass("Confirm password: ")
    if password != confirmPassword:
        print("Passwords do not match.")
        return

    password_hash = hashPassword(password)
    user_id = insertUser(name, email, password_hash)
    if(user_id):
        print("User created successfully.")
        print(f"User ID: {user_id}")


def loginUser():
    email = input("Enter email: ").strip().lower()

    if not validateEmail(email):
        print("Invalid email")
        return

    password = getpass("Enter password: ")

    if not password:
        print("Invalid password")
        return

    user = fetchUserByEmail(email)

    if not user:
        print("Invalid email or password.")
        return

    user_id = user[0]
    name = user[1]
    password_hash = user[3]
    role = user[4]

    if not verifyPassword(password, password_hash):
        print("Invalid email or password.")
        return

    token, token_hash, expires_at = generateToken()

    session_id = createUserSession(
        user_id,
        token_hash,
        expires_at
    )

    return {
        "user_id": user_id,
        "session_id": session_id,
        "name": name,
        "role": role,
        "token": token,
        "expires_at": expires_at
    }

def showUserAdminMenu(token):
    while True:
        admin = requireRole(token, ["SUPER_ADMIN"])

        if not admin:
            return

        userInput = input("""
            Super Admin Menu
            1. View all users
            2. Create user
            3. Update user
            4. Delete user
            9. Logout
            Choice: """)

        match userInput:
            case "1":
                selectAllUsers(token)

            case "2":
                createNormalUser(token)
                pass

            case "3":
                updateNormalUser(token)
                pass

            case "4":
                deleteNormalUser(token)
                pass

            case "9":
                logoutUser(token)
                return

            case _:
                print("Invalid choice")

def selectAllUsers(token):
    admin = requireRole(token, ["SUPER_ADMIN"])

    if not admin:
        return

    users = fetchAllUserDetails()

    if users:
        for user in users:
            # Avoid printing password hashes and tokens.
            print(user)
    else:
        print("No users found.")




def logoutUser(token):
    if not token:
        print("No active session.")
        return False

    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    if revokeUserSession(token_hash):
        print("Logged out successfully.")
        return True

    print("Session was already revoked or does not exist.")
    return False

def createNormalUser(token):
    admin = requireRole(token, ["SUPER_ADMIN"])

    if not admin:
        return

    name = input("Enter name: ").strip()
    if not validateLen(name):
        print("Invalid name")
        return

    email = input("Enter email: ").strip().lower()
    if not validateEmail(email):
        print("Invalid email")
        return

    if checkWhetherEmailExist(email):
        print("Email already exists.")
        return

    password = getpass("Enter password: ")
    if not validatePassword(password):
        return

    confirmPassword = getpass("Confirm password: ")
    if password != confirmPassword:
        print("Passwords do not match.")
        return

    password_hash = hashPassword(password)

    user_id = insertUser(name, email, password_hash)
    if(user_id):
        print("User created successfully.")
        print(f"User ID: {user_id}")



def updateNormalUser(token):
    admin = requireRole(token, ["SUPER_ADMIN"])
    if not admin:
        return

    email = input("Enter user email to update: ").strip().lower()
    if not validateEmail(email):
        print("Invalid email")
        return

    name = input("Enter new name: ").strip()
    if not validateLen(name):
        print("Invalid name")
        return

    newEmail = input("Enter new email: ").strip().lower()
    if not validateEmail(newEmail):
        print("Invalid email")
        return

    password_hash = None
    change_password = input("Change password? (y/n): ").strip().lower()

    if change_password == "y":
        from getpass import getpass
        password = getpass("Enter new password: ")
        if not password:
            print("Invalid password")
            return
        password_hash = hashPassword(password)

    updated = updateNormalUserData(
        email, name, newEmail, password_hash
    )

    if updated:
        print("User updated successfully.")
    else:
        print("User not found or cannot be modified.")


def deleteNormalUser(token):
    admin = requireRole(token, ["SUPER_ADMIN"])
    if not admin:
        return

    email = input("Enter user email to delete: ").strip().lower()
    if not validateEmail(email):
        print("Invalid user ID")
        return

    deleted = deleteNormalUserData(email)

    if deleted:
        print("User deleted successfully.")
    else:
        print("User not found or cannot be deleted.")
