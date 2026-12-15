

import hashlib
from datetime import datetime, timedelta, timezone

from auth import (
    hashPassword,
    verifyPassword,
    generateToken,
    validateToken,
    requireRole
)

from database import (
    insertUser,
    createUserSession,
    revokeUserSession
)


def create_test_session(role="USER"):
    password_hash = hashPassword("TestPassword123!")

    user_id = insertUser(
        "Test User",
        f"{role.lower()}@test.com",
        password_hash
    )

    # Change the role directly for the SUPER_ADMIN test
    if role == "SUPER_ADMIN":
        from database import getConnection

        with getConnection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    UPDATE users
                    SET role = 'SUPER_ADMIN'
                    WHERE id = %s
                """, (user_id,))

    token, token_hash, expires_at = generateToken()

    createUserSession(user_id, token_hash, expires_at)

    return token, token_hash


def test_valid_password():
    password_hash = hashPassword("TestPassword123!")

    assert verifyPassword(
        "TestPassword123!",
        password_hash
    ) is True


def test_invalid_password():
    password_hash = hashPassword("TestPassword123!")

    assert verifyPassword(
        "WrongPassword123!",
        password_hash
    ) is False


def test_invalid_credentials():
    password_hash = hashPassword("TestPassword123!")

    # Simulates checking credentials during login
    assert verifyPassword(
        "WrongPassword123!",
        password_hash
    ) is False


def test_valid_token():
    token, token_hash = create_test_session()

    user = validateToken(token)

    assert user is not None
    assert user["role"] == "USER"


def test_expired_token():
    token, token_hash = create_test_session()

    expired_time = datetime.now(timezone.utc) - timedelta(minutes=5)

    from database import getConnection

    with getConnection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE user_sessions
                SET expires_at = %s
                WHERE token_hash = %s
            """, (expired_time, token_hash))

    assert validateToken(token) is None


def test_revoked_token():
    token, token_hash = create_test_session()

    assert revokeUserSession(token_hash) is True

    assert validateToken(token) is None


def test_user_cannot_access_admin_functionality():
    token, token_hash = create_test_session("USER")

    assert requireRole(token, ["SUPER_ADMIN"]) is None


def test_admin_can_access_admin_functionality():
    token, token_hash = create_test_session("SUPER_ADMIN")

    user = requireRole(token, ["SUPER_ADMIN"])

    assert user is not None
    assert user["role"] == "SUPER_ADMIN"
