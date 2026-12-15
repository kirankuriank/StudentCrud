from student_service import *
from user_service import *

def userManagement():
    while True:
        userInput = input("""
            Enter choice:
            1. Register new user
            2. Login existing user
            3. Stop
            Choice: """)
        match userInput:
            case "1":
                registerUser()
            case "2":
                session = loginUser()
                if session:
                    print("Login successful")
                    print("Welcome,", session["name"])
                    
                    if session["role"] == "SUPER_ADMIN":
                        showUserAdminMenu(session["token"])
                    else:
                        askUser(session["token"])
            case "3":
                print("Goodbye!")
                break
            case _:
                print("Invalid choice")



if __name__ == "__main__":
    try:
        userManagement()
    finally:
        closePool()
