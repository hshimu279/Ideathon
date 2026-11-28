
import hashlib
import hmac
import secrets

from database.database import get_connection


# -----------------------------------------
# PASSWORD SECURITY
# -----------------------------------------

def hash_password(password):
    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        200000
    )

    return salt.hex() + ":" + password_hash.hex()


def verify_password(password, stored_hash):
    try:
        salt_hex, hash_hex = stored_hash.split(":")
        salt = bytes.fromhex(salt_hex)

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            200000
        )

        return hmac.compare_digest(
            new_hash.hex(),
            hash_hex
        )

    except (ValueError, TypeError):
        return False


# -----------------------------------------
# USER REGISTRATION
# -----------------------------------------

def register_user(
    name,
    email,
    password,
    role,
    restaurant_name=None,
    address=None,
    phone=None
):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        password_hash = hash_password(password)

        cursor.execute("""
            INSERT INTO users
            (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (
            name.strip(),
            email.strip().lower(),
            password_hash,
            role
        ))

        user_id = cursor.lastrowid

        if role == "restaurant":
            cursor.execute("""
                INSERT INTO restaurants
                (user_id, restaurant_name, address, phone)
                VALUES (?, ?, ?, ?)
            """, (
                user_id,
                restaurant_name.strip(),
                address.strip(),
                phone.strip() if phone else ""
            ))

        connection.commit()
        return True, "Account created successfully!"

    except Exception as error:
        connection.rollback()

        if "UNIQUE constraint failed" in str(error):
            return False, "This email is already registered."

        return False, "Registration failed: " + str(error)

    finally:
        connection.close()


# -----------------------------------------
# USER LOGIN
# -----------------------------------------

def login_user(email, password, role):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM users
            WHERE email = ? AND role = ?
        """, (
            email.strip().lower(),
            role
        ))

        user = cursor.fetchone()

        if user is None:
            return None

        if verify_password(password, user["password_hash"]):
            return {
                "user_id": user["user_id"],
                "name": user["name"],
                "email": user["email"],
                "role": user["role"]
            }

        return None

    finally:
        connection.close()


# -----------------------------------------
# GET RESTAURANT DETAILS
# -----------------------------------------

def get_restaurant_details(user_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM restaurants
            WHERE user_id = ?
        """, (user_id,))

        restaurant = cursor.fetchone()

        return dict(restaurant) if restaurant else None

    finally:
        connection.close()
