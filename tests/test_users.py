
import pytest
import psycopg2

from database import (
    insertUser,
    fetchUserByEmail,
    checkWhetherEmailExist,
    deleteNormalUserData
)


def test_insert_user():
    user_id = insertUser(
        "Test User",
        "testuser@test.com",
        "test_password_hash"
    )

    assert user_id > 0


def test_check_existing_email():
    insertUser(
        "Test User",
        "testuser@test.com",
        "test_password_hash"
    )

    assert checkWhetherEmailExist("testuser@test.com") is True


def test_check_non_existing_email():
    assert checkWhetherEmailExist("missing@test.com") is False


def test_duplicate_email():
    insertUser(
        "First User",
        "duplicate@test.com",
        "password_hash_1"
    )

    with pytest.raises(psycopg2.errors.UniqueViolation):
        insertUser(
            "Second User",
            "duplicate@test.com",
            "password_hash_2"
        )


def test_fetch_user_by_email():
    insertUser(
        "Test User",
        "testuser@test.com",
        "test_password_hash"
    )

    user = fetchUserByEmail("testuser@test.com")

    assert user is not None
    assert user[2] == "testuser@test.com"


def test_delete_user():
    insertUser(
        "Test User",
        "testuser@test.com",
        "test_password_hash"
    )

    result = deleteNormalUserData("testuser@test.com")

    assert result is True
    assert fetchUserByEmail("testuser@test.com") is None


def test_delete_non_existing_user():
    result = deleteNormalUserData("missing@test.com")

    assert result is False
