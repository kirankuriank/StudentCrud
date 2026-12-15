
import pytest

from database import (
    insertData,
    fetchAllStudents,
    getStudentDataById,
    updateStudentData,
    deleteStudentData
)


def create_test_student():
    return insertData(
        "Test Student",
        "student@test.com",
        "9876543210",
        25,
        "Python",
        "Kochi"
    )


def test_insert_student():
    student_id = create_test_student()

    assert student_id is not None
    assert student_id > 0


def test_fetch_all_students():
    create_test_student()

    students = fetchAllStudents()

    assert len(students) == 1
    assert students[0][1] == "Test Student"


def test_fetch_student_by_id():
    student_id = create_test_student()

    student = getStudentDataById(student_id)

    assert student is not None
    assert student[0] == student_id
    assert student[1] == "Test Student"


def test_fetch_non_existing_student():
    student = getStudentDataById(999999)

    assert student is None


def test_update_student():
    student_id = create_test_student()

    result = updateStudentData(
        student_id,
        "Updated Student",
        "updated@test.com",
        "9876543211",
        26,
        "Java",
        "Thrissur"
    )

    assert result is True

    student = getStudentDataById(student_id)

    assert student[1] == "Updated Student"
    assert student[2] == "updated@test.com"


def test_update_non_existing_student():
    result = updateStudentData(
        999999,
        "Updated Student",
        "updated@test.com",
        "9876543211",
        26,
        "Java",
        "Thrissur"
    )

    assert result is False


def test_delete_student():
    student_id = create_test_student()

    result = deleteStudentData(student_id)

    assert result is True
    assert getStudentDataById(student_id) is None


def test_delete_non_existing_student():
    result = deleteStudentData(999999)

    assert result is False
