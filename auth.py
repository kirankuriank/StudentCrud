import bcrypt
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
from database import *

def hashPassword(password):
    password_bytes = password.encode("utf-8")
    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters.")
    if len(password_bytes) > 72:
        raise ValueError("Password cannot exceed 72 UTF-8 bytes.")
    hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return hashed.decode("utf-8")


def verifyPassword(password, password_hash):
    password_bytes = password.encode("utf-8")
    hash_bytes = password_hash.encode("utf-8")
    return bcrypt.checkpw(password_bytes, hash_bytes)


def generateToken():
    # Generate a cryptographically secure random token
    token = secrets.token_urlsafe(32)
    # Store a hash of the token in the database
    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()
    # Token expires after 30 minutes
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=30)
    return token, token_hash, expires_at

#######################################


def validateToken(token):
    if not token:
        print("Token is missing.")
        return None
    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()
    user = fetchUserByTokenHash(token_hash)
    if not user:
        print("Invalid token.")
        return None
    user_id = user[0]
    name = user[1]
    email = user[2]
    role = user[3]
    expires_at = user[4]
    revoked_at = user[5]
    # Check whether the session was revoked
    if revoked_at is not None:
        print("Session has been revoked.")
        return None
    # Check whether expiry exists
    if expires_at is None:
        revokeUserSession(token_hash)
        print("Session expiry is missing.")
        return None
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    # Check session expiry
    if datetime.now(timezone.utc) >= expires_at:
        revokeUserSession(token_hash)
        print("Session has expired.")
        return None
    return {
        "user_id": user_id,
        "name": name,
        "email": email,
        "role": role
    }

def requireRole(token, allowed_roles):
    user = validateToken(token)

    if not user:
        print("Authentication failed. Please log in again.")
        return None

    if user["role"] not in allowed_roles:
        print("Access denied. You do not have permission.")
        return None

    return user

    if not token:
        return False

    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    with getConnection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE users
                SET auth_token = NULL,
                    token_expires_at = NULL
                WHERE auth_token = %s
            """, (token_hash,))

            return cursor.rowcount > 0



def fetchUserByTokenHash(token_hash):
    with getConnection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    u.id,
                    u.name,
                    u.email,
                    u.role,
                    s.expires_at,
                    s.revoked_at
                FROM user_sessions s
                JOIN users u ON u.id = s.user_id
                WHERE s.token_hash = %s
            """, (token_hash,))

            return cursor.fetchone()

