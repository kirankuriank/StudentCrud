from config import connection_pool
from contextlib import contextmanager
import logging,psycopg2

logger = logging.getLogger(__name__)

@contextmanager
def getConnection():
    connection = connection_pool.getconn()
    try:
        with connection:
            yield connection
    finally:
        connection_pool.putconn(connection)

def closePool():
    if not connection_pool.closed:
        connection_pool.closeall()
        print("Database connection pool closed.")



def fetchAllStudents():

    try:
        with getConnection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT id, name, email, phone, age, course, address, created_at
                    FROM students
                    ORDER BY id
                """)
                return cursor.fetchall()
    except psycopg2.Error:
        logger.exception("Failed to fetch student records")
        raise

def insertData(name, email, phone, age, course, address):
    try:
        with getConnection() as connection:
            with connection.cursor() as cursor:
                query = """
                INSERT INTO students
                    (name, email, phone, age, course, address)
                VALUES
                    (%s, %s, %s, %s, %s, %s)
                RETURNING id
                """
                cursor.execute(query, (name, email, phone, age, course, address))
                student_id = cursor.fetchone()[0]
                return student_id
    except psycopg2.Error:
        logger.exception("Failed to insert student record")
        raise

def getStudentDataById(studentId):
    try:
        with getConnection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT id, name, email, phone, age, course, address, created_at
                    FROM students
                    WHERE id = %s
                """, (studentId,))
                return cursor.fetchone()
    except psycopg2.Error:
        logger.exception("Failed to get student record")
        raise

def updateStudentData(studentId,name, email, phone, age, course, address):
    try:
        with getConnection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    UPDATE students
                    SET
                        name = %s,
                        email = %s,
                        phone = %s,
                        age = %s,
                        course = %s,
                        address = %s
                    WHERE id = %s
                """, (
                    name,
                    email,
                    phone,
                    age,
                    course,
                    address,
                    studentId
                ))
                return cursor.rowcount > 0
    except psycopg2.Error:
        logger.exception("Failed to update student record")
        raise

def deleteStudentData(studentId):
    try:
        with getConnection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM students WHERE id = %s",
                    (studentId,)
                )
                return cursor.rowcount > 0
    except psycopg2.Error:
        logger.exception("Failed to delete student record")
        raise

def checkWhetherEmailExist(email):
    try:
        with getConnection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT EXISTS(
                        SELECT 1 FROM users WHERE email = %s
                    )
                """, (email,))

                return cursor.fetchone()[0]
    except psycopg2.Error:
        logger.exception("Failed to fetch user record")
        raise

def insertUser(name, email, password_hash):
    try:
        with getConnection() as connection:
            with connection.cursor() as cursor:
                query = """
                    INSERT INTO users
                        (name, email, password_hash, role)
                    VALUES
                        (%s, %s, %s, 'USER')
                    RETURNING id
                """
                cursor.execute(
                    query,
                    (name, email, password_hash)
                )
                user_id = cursor.fetchone()[0]
                return user_id
    except psycopg2.Error:
        logger.exception("Failed to insert user record")
        raise

def fetchUserByEmail(email):
    try:
        with getConnection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""SELECT id, name, email, password_hash, role
                    FROM users
                    WHERE email = %s
                    """,(email,)
                )
                return cursor.fetchone()
    except psycopg2.Error:
        logger.exception("Failed to fetch user record")
        raise


def fetchAllUserDetails():
    try:
        with getConnection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""SELECT id, name, email, role, created_at
                    FROM users
                    ORDER BY id""")
                return cursor.fetchall()
    except psycopg2.Error:
        logger.exception("Failed to fetch user records")
        raise

def updateNormalUserData(email, name, newEmail, password_hash=None):
    try:
        with getConnection() as connection:
            with connection.cursor() as cursor:

                if password_hash is not None:
                    cursor.execute("""
                        UPDATE users
                        SET name = %s,
                            email = %s,
                            password_hash = %s
                        WHERE email = %s AND role = 'USER'
                        RETURNING id
                    """, (name, newEmail, password_hash, email))

                    user = cursor.fetchone()

                    if not user:
                        return False

                    user_id = user[0]

                    cursor.execute("""
                        UPDATE user_sessions
                        SET revoked_at = CURRENT_TIMESTAMP
                        WHERE user_id = %s
                        AND revoked_at IS NULL
                    """, (user_id,))

                    return True

                else:
                    cursor.execute("""
                        UPDATE users
                        SET name = %s,
                            email = %s
                        WHERE email = %s AND role = 'USER'
                    """, (name, newEmail, email))

                    return cursor.rowcount > 0
    except psycopg2.Error:
        logger.exception("Failed to update normal user record")
        raise

def deleteNormalUserData(email):
    try:
        with getConnection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM users
                    WHERE email = %s AND role = 'USER'
                """, (email,))

                return cursor.rowcount > 0
    except psycopg2.Error:
        logger.exception("Failed to delete user record")
        raise

def createUserSession(user_id, token_hash, expires_at):
    with getConnection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO user_sessions
                    (user_id, token_hash, expires_at)
                VALUES (%s, %s, %s)
                RETURNING id
            """, (user_id, token_hash, expires_at))

            return cursor.fetchone()[0]

def revokeUserSession(token_hash):
    with getConnection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE user_sessions
                SET revoked_at = CURRENT_TIMESTAMP
                WHERE token_hash = %s
                  AND revoked_at IS NULL
            """, (token_hash,))

            return cursor.rowcount > 0
