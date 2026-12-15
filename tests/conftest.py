
import os
import pytest
from dotenv import load_dotenv

# Load test database configuration BEFORE importing database.py
load_dotenv(".env.test", override=True)

# Safety check: never run tests against the normal database
if os.getenv("DB_NAME") != "student_management_test":
    raise RuntimeError("Tests must use student_management_test database")

from database import getConnection


@pytest.fixture(autouse=True)
def clean_database():
    # Clean test data before each test
    with getConnection() as connection:
       with getConnection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM user_sessions")
                cursor.execute("DELETE FROM students")
                cursor.execute("DELETE FROM users")

    yield

    # Clean test data after each test
    with getConnection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                TRUNCATE TABLE
                    user_sessions,
                    students,
                    users
                RESTART IDENTITY CASCADE
            """)
