import mysql.connector
from mysql.connector import Error
import mysql.connector
from mysql.connector import Error


def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="clinic"
        )

        return connection

    except Error as e:
        print("Database connection error:", e)
        return None


def initialize_database():
    connection = get_db_connection()

    if connection is None:
        print("Could not connect to the clinic database.")
        return

    cursor = connection.cursor()

    tables = [

        """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            full_name VARCHAR(100) NOT NULL,
            email VARCHAR(120) NOT NULL UNIQUE,
            phone VARCHAR(20),
            password_hash VARCHAR(255) NOT NULL,
            role ENUM('patient', 'doctor', 'admin')
                NOT NULL DEFAULT 'patient',
            language VARCHAR(20) DEFAULT 'English',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS clinics (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(150) NOT NULL,
            address VARCHAR(255),
            phone VARCHAR(20),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS doctors (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            clinic_id INT NOT NULL,
            specialization VARCHAR(100),
            available BOOLEAN DEFAULT TRUE,

            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            FOREIGN KEY (clinic_id)
                REFERENCES clinics(id)
                ON DELETE CASCADE
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS appointments (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_id INT NOT NULL,
            doctor_id INT NOT NULL,
            clinic_id INT NOT NULL,
            appointment_date DATE NOT NULL,
            appointment_time TIME NOT NULL,
            reason TEXT,

            status ENUM(
                'pending',
                'confirmed',
                'completed',
                'cancelled'
            ) DEFAULT 'pending',

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (patient_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            FOREIGN KEY (doctor_id)
                REFERENCES doctors(id)
                ON DELETE CASCADE,

            FOREIGN KEY (clinic_id)
                REFERENCES clinics(id)
                ON DELETE CASCADE
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS queue (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_id INT NOT NULL,
            clinic_id INT NOT NULL,
            appointment_id INT NULL,
            queue_number INT NOT NULL,

            status ENUM(
                'waiting',
                'called',
                'serving',
                'completed',
                'cancelled'
            ) DEFAULT 'waiting',

            joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (patient_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            FOREIGN KEY (clinic_id)
                REFERENCES clinics(id)
                ON DELETE CASCADE,

            FOREIGN KEY (appointment_id)
                REFERENCES appointments(id)
                ON DELETE SET NULL
        )
        """
    ]
    cursor.execute(
        """
        INSERT INTO clinics (name, address, phone)
        SELECT %s, %s, %s
        WHERE NOT EXISTS (
            SELECT 1 FROM clinics WHERE name = %s
        )
        """,
        (
            "ClinicQueue Central Clinic",
            "Douala, Cameroon",
            "+237 600 000 000",
            "ClinicQueue Central Clinic"
        )
    )
    print("clinic database initialised succesfully")


    try:
        for table in tables:
            cursor.execute(table)

        connection.commit()

        print("ClinicQueue database tables initialized successfully.")

    except Error as e:
        print("Database initialization error:", e)

    finally:
        cursor.close()
        connection.close()

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="clinic"
        )

        if connection.is_connected():
            return connection

    except Error as e:
        print("Database connection error:", e)

    return None