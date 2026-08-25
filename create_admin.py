from werkzeug.security import generate_password_hash
from database.db import get_db_connection


full_name = "ClinicQueue Admin"
email = "admin@clinicqueue.com"
password = "Admin@12345"

connection = get_db_connection()

if connection is None:
    print("Database connection failed.")
    exit()

cursor = connection.cursor()

try:

    password_hash = generate_password_hash(password)

    cursor.execute("""
        INSERT INTO users
        (full_name, email, password_hash, role)
        VALUES (%s, %s, %s, %s)
    """, (
        full_name,
        email,
        password_hash,
        "admin"
    ))

    connection.commit()

    print("Admin account created successfully.")
    print("Email:", email)
    print("Password:", password)

except Exception as error:

    connection.rollback()

    print("ADMIN CREATION ERROR:", error)

finally:

    cursor.close()
    connection.close()