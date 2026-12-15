from auth import *
from validators import *
from user_service import logoutUser

def askUser(token):
    while True:
        user = requireRole(token, ["USER", "SUPER_ADMIN"])
        if not user:
            return
        userInput = input("""
            Enter choice:
            1. View all students
            2. Insert new student
            3. Get student by ID
            4. Update student
            5. Delete Student
            9. Stop
            Choice: """)
        match userInput:
            case "1":
                if requireRole(token, ["USER", "SUPER_ADMIN"]):
                    selectAllStudents(token)
            case "2":
                if requireRole(token, ["USER", "SUPER_ADMIN"]):
                    addNewStudent(token)
            case "3":
                if requireRole(token, ["USER", "SUPER_ADMIN"]):
                    getStudentById(token)
            case "4":
                if requireRole(token, ["USER", "SUPER_ADMIN"]):
                    updateStudent(token)
            case "5":
                if requireRole(token, ["USER", "SUPER_ADMIN"]):
                    deleteStudent(token) 
            case "9":
                logoutUser(token)
                return
            case _:
                print("Invalid choice")

def selectAllStudents(token):
    if not requireRole(token, ["USER", "SUPER_ADMIN"]):
        return
    students = fetchAllStudents();
    if students:
        print("\n".join(str(value) for value in students))
    else:
        print("\n no data")



def addNewStudent(token):
    if not requireRole(token, ["USER", "SUPER_ADMIN"]):
        return
    name = input("Enter student name: ").strip()
    if not validateLen(name):
        print("Invalid name")
        return
    email = input("Enter email: ").strip().lower()
    if not validateEmail(email):
        print("Invalid email")
        return
    phone = input("Enter phone number: ").strip()
    if not validatePhone(phone):
        print("Invalid phone number")
        return
    age = input("Enter age: ").strip()
    if not validateAge(age):
        print("Invalid age")
        return
    age = int(age)
    course = input("Enter course: ").strip()
    if not validateLen(course):
        print("Invalid course")
        return
    address = input("Enter address: ").strip()
    if not validateLen(address):
        print("Invalid address")
        return
    student_id = insertData(name, email, phone, age, course, address)
    if student_id:
        print(f"\nStudent added successfully!")
        print(f"Student ID: {student_id}")

def getStudentById(token):
    if not requireRole(token, ["USER", "SUPER_ADMIN"]):
        return
    studentId = input("Enter student id:   ")
    if not studentId.isdigit() or int(studentId) <= 0:
        print("Invalid student ID")
        return
    student=getStudentDataById(studentId)
    if student:
        print(student)
    else:
        print("Student not found")

def deleteStudent(token):
    if not requireRole(token, ["USER", "SUPER_ADMIN"]):
        return
    studentId = input("Enter student id:   ")
    if not studentId.isdigit() or int(studentId) <= 0:
        print("Invalid student ID")
        return
    isRowDeleted = deleteStudentData(studentId)
    if isRowDeleted:
        print("Student deleted successfully.")
    else:
        print("Student not found.")

def updateStudent(token):
    if not requireRole(token, ["USER", "SUPER_ADMIN"]):
        return
    studentId = input("Enter student id:   ")
    if not studentId.isdigit() or int(studentId) <= 0:
        print("Invalid student ID")
        return
    name = input("Enter student name: ").strip()
    if not validateLen(name):
        print("Invalid name")
        return
    email = input("Enter email: ").strip().lower()
    if not validateEmail(email):
        print("Invalid email")
        return
    phone = input("Enter phone number: ").strip()
    if not validatePhone(phone):
        print("Invalid phone number")
        return
    age = input("Enter age: ").strip()
    if not validateAge(age):
        print("Invalid age")
        return
    age = int(age)
    course = input("Enter course: ").strip()
    if not validateLen(course):
        print("Invalid course")
        return
    address = input("Enter address: ").strip()
    if not validateLen(address):
        print("Invalid address")
        return
    isRowUpdated = updateStudentData(studentId,name, email, phone, age, course, address)
    if isRowUpdated:
        print("Student updated successfully.")
    else:
        print("Student not found.")

