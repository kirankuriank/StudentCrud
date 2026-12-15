import re


def validateEmail(email):
    email = email.strip().lower()

    pattern = r"^[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+$"

    return bool(re.fullmatch(pattern, email))

def validatePhone(phone):
    pattern = r"^[6-9]\d{9}$"
    return bool(re.fullmatch(pattern, phone))

def validateAge(age):
    if age.isdigit() and 0 < int(age) <= 150:
        return True
    return False

def validateLen(strVal):
    if strVal and len(strVal.strip()) > 0:
        return True
    return False

def validatePassword(password):
    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return False

    if len(password.encode("utf-8")) > 72:
        print("Password cannot exceed 72 UTF-8 bytes.")
        return False

    return True
