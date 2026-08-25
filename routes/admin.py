from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from database.db import get_db_connection


admin = Blueprint("admin", __name__)


# =========================================================
# ADMIN DASHBOARD
# =========================================================

@admin.route("/admin/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        # -------------------------
        # TOTAL PATIENTS
        # -------------------------

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM users
            WHERE role = 'patient'
        """)

        total_patients = cursor.fetchone()["total"]


        # -------------------------
        # TOTAL DOCTORS
        # -------------------------

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM doctors
        """)

        total_doctors = cursor.fetchone()["total"]


        # -------------------------
        # TOTAL APPOINTMENTS
        # -------------------------

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM appointments
        """)

        total_appointments = cursor.fetchone()["total"]


        # -------------------------
        # TOTAL QUEUE ENTRIES
        # -------------------------

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM queue
        """)

        active_queue = cursor.fetchone()["total"]


        # -------------------------
        # DASHBOARD
        # -------------------------

        return render_template(
            "admin/dashboard.html",
            total_patients=total_patients,
            total_doctors=total_doctors,
            total_appointments=total_appointments,
            active_queue=active_queue
        )


    except Exception as error:

        print("ADMIN DASHBOARD ERROR:", error)

        return f"ADMIN DASHBOARD ERROR: {error}"


    finally:

        cursor.close()
        connection.close()


# =========================================================
# DOCTOR MANAGEMENT
# =========================================================

@admin.route("/admin/doctors")
def doctors():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                doctors.id,
                doctors.user_id,
                doctors.clinic_id,
                doctors.specialization,
                doctors.available,
                users.full_name,
                users.email,
                clinics.name AS clinic_name

            FROM doctors

            INNER JOIN users
                ON doctors.user_id = users.id

            LEFT JOIN clinics
                ON doctors.clinic_id = clinics.id

            ORDER BY users.full_name
        """)

        doctors_list = cursor.fetchall()


        return render_template(
            "admin/doctors.html",
            doctors=doctors_list
        )


    except Exception as error:

        print("ADMIN DOCTORS ERROR:", error)

        return f"ADMIN DOCTORS ERROR: {error}"


    finally:

        cursor.close()
        connection.close()
# =========================================================
# ADMIN PATIENTS
# =========================================================

@admin.route("/admin/patients")
def patients():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                id,
                full_name,
                email,
                phone
            FROM users
            WHERE role = 'patient'
            ORDER BY full_name
        """)

        patients_list = cursor.fetchall()

        return render_template(
            "admin/patients.html",
            patients=patients_list
        )

    except Exception as error:

        print("ADMIN PATIENTS ERROR:", error)

        return f"ADMIN PATIENTS ERROR: {error}"

    finally:

        cursor.close()
        connection.close()
# =========================================================
# ADMIN APPOINTMENTS
# =========================================================

@admin.route("/admin/appointments")
def appointments():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                appointments.id,
                appointments.appointment_date,
                appointments.appointment_time,
                appointments.reason,
                appointments.status,
                patient.full_name AS patient_name,
                doctor_user.full_name AS doctor_name,
                clinics.name AS clinic_name

            FROM appointments

            INNER JOIN users AS patient
                ON appointments.patient_id = patient.id

            INNER JOIN doctors
                ON appointments.doctor_id = doctors.id

            INNER JOIN users AS doctor_user
                ON doctors.user_id = doctor_user.id

            INNER JOIN clinics
                ON appointments.clinic_id = clinics.id

            ORDER BY
                appointments.appointment_date ASC,
                appointments.appointment_time ASC
        """)

        appointments_list = cursor.fetchall()

        return render_template(
            "admin/appointments.html",
            appointments=appointments_list
        )

    except Exception as error:

        print("ADMIN APPOINTMENTS ERROR:", error)

        return f"ADMIN APPOINTMENTS ERROR: {error}"

    finally:

        cursor.close()
        connection.close()


# =========================================================
# ADMIN CLINICS
# =========================================================

@admin.route("/admin/clinics")
def clinics():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                id,
                name,
                address,
                phone
            FROM clinics
            ORDER BY name
        """)

        clinics_list = cursor.fetchall()

        return render_template(
            "admin/clinics.html",
            clinics=clinics_list
        )

    except Exception as error:

        print("ADMIN CLINICS ERROR:", error)

        return f"ADMIN CLINICS ERROR: {error}"

    finally:

        cursor.close()
        connection.close()


# =========================================================
# ADMIN QUEUE
# =========================================================

# =========================================================
# ADMIN QUEUE MONITOR
# =========================================================

@admin.route("/admin/queue")
def queue_monitor():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                queue.id,
                queue.patient_id,
                queue.clinic_id,
                queue.appointment_id,
                queue.queue_number,
                queue.status,

                users.full_name AS patient_name,

                clinics.name AS clinic_name

            FROM queue

            INNER JOIN users
                ON queue.patient_id = users.id

            INNER JOIN clinics
                ON queue.clinic_id = clinics.id

            ORDER BY
                queue.queue_number ASC
        """)

        queue_entries = cursor.fetchall()

        return render_template(
            "admin/queue.html",
            queue_entries=queue_entries
        )

    except Exception as error:

        print("ADMIN QUEUE ERROR:", error)

        return f"ADMIN QUEUE ERROR: {error}"

    finally:

        cursor.close()
        connection.close()
# =========================================================
# ADD DOCTOR
# =========================================================

@admin.route("/admin/doctors/add", methods=["GET", "POST"])
def add_doctor():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        # GET - show form
        if request.method == "GET":

            cursor.execute("""
                SELECT
                    id,
                    name
                FROM clinics
                ORDER BY name
            """)

            clinics = cursor.fetchall()

            return render_template(
                "admin/add_doctor.html",
                clinics=clinics
            )


        # POST - receive form
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        specialization = request.form.get("specialization", "").strip()
        clinic_id = request.form.get("clinic_id")


        if not full_name or not email or not password:
            flash("Name, email and password are required.")
            return redirect(url_for("admin.add_doctor"))


        if not specialization:
            flash("Please enter the doctor's specialization.")
            return redirect(url_for("admin.add_doctor"))


        if not clinic_id:
            flash("Please select a clinic.")
            return redirect(url_for("admin.add_doctor"))


        # Check existing email
        cursor.execute("""
            SELECT id
            FROM users
            WHERE email = %s
        """, (email,))

        existing_user = cursor.fetchone()

        if existing_user:
            flash("A user with this email already exists.")
            return redirect(url_for("admin.add_doctor"))


        # Hash password
        from werkzeug.security import generate_password_hash

        password_hash = generate_password_hash(password)


        # Create user
        cursor.execute("""
            INSERT INTO users
            (
                full_name,
                email,
                phone,
                password_hash,
                role
            )
            VALUES (%s, %s, %s, %s, 'doctor')
        """, (
            full_name,
            email,
            phone,
            password_hash
        ))

        user_id = cursor.lastrowid


        # Create doctor
        cursor.execute("""
            INSERT INTO doctors
            (
                user_id,
                clinic_id,
                specialization,
                available
            )
            VALUES (%s, %s, %s, TRUE)
        """, (
            user_id,
            clinic_id,
            specialization
        ))


        connection.commit()

        flash("Doctor added successfully.")

        return redirect(url_for("admin.doctors"))


    except Exception as error:

        connection.rollback()

        print("ADD DOCTOR ERROR:", error)

        return f"ADD DOCTOR ERROR: {error}"


    finally:

        cursor.close()
        connection.close()
# =========================================================
# ADD PATIENT
# =========================================================

@admin.route("/admin/patients/add", methods=["GET", "POST"])
def add_patient():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    if request.method == "GET":

        return render_template(
            "admin/add_patient.html"
        )

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        full_name = request.form.get(
            "full_name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        phone = request.form.get(
            "phone",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )


        if not full_name:
            flash("Please enter the patient's name.")
            return redirect(url_for("admin.add_patient"))


        if not email:
            flash("Please enter the patient's email.")
            return redirect(url_for("admin.add_patient"))


        if not password:
            flash("Please create a password.")
            return redirect(url_for("admin.add_patient"))


        # Check if email already exists

        cursor.execute("""
            SELECT id
            FROM users
            WHERE email = %s
        """, (email,))

        existing_user = cursor.fetchone()


        if existing_user:

            flash(
                "A user with this email already exists."
            )

            return redirect(
                url_for("admin.add_patient")
            )


        # Password hashing

        from werkzeug.security import generate_password_hash

        password_hash = generate_password_hash(
            password
        )


        # Create patient account

        cursor.execute("""
            INSERT INTO users
            (
                full_name,
                email,
                phone,
                password_hash,
                role
            )
            VALUES
            (
                %s,
                %s,
                %s,
                %s,
                'patient'
            )
        """, (
            full_name,
            email,
            phone,
            password_hash
        ))


        connection.commit()


        flash(
            "Patient added successfully."
        )


        return redirect(
            url_for("admin.patients")
        )


    except Exception as error:

        connection.rollback()

        print(
            "ADD PATIENT ERROR:",
            error
        )

        return (
            f"ADD PATIENT ERROR: {error}"
        )


    finally:

        cursor.close()
        connection.close()
# =========================================================
# ADD CLINIC
# =========================================================

@admin.route("/admin/clinics/add", methods=["GET", "POST"])
def add_clinic():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    if request.method == "GET":
        return render_template("admin/add_clinic.html")

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        name = request.form.get("name", "").strip()
        address = request.form.get("address", "").strip()
        phone = request.form.get("phone", "").strip()

        if not name:
            flash("Clinic name is required.")
            return redirect(url_for("admin.add_clinic"))

        if not address:
            flash("Clinic address is required.")
            return redirect(url_for("admin.add_clinic"))

        # Check if clinic already exists

        cursor.execute("""
            SELECT id
            FROM clinics
            WHERE name = %s
        """, (name,))

        existing_clinic = cursor.fetchone()

        if existing_clinic:

            flash("A clinic with this name already exists.")

            return redirect(
                url_for("admin.add_clinic")
            )

        # Create clinic

        cursor.execute("""
            INSERT INTO clinics
            (
                name,
                address,
                phone
            )
            VALUES
            (
                %s,
                %s,
                %s
            )
        """, (
            name,
            address,
            phone
        ))

        connection.commit()

        flash("Clinic added successfully.")

        return redirect(
            url_for("admin.clinics")
        )

    except Exception as error:

        connection.rollback()

        print(
            "ADD CLINIC ERROR:",
            error
        )

        return f"ADD CLINIC ERROR: {error}"

    finally:

        cursor.close()
        connection.close()
# =========================================================
# CONFIRM APPOINTMENT
# =========================================================
# =========================================================
# CONFIRM APPOINTMENT + CREATE QUEUE ENTRY
# =========================================================

@admin.route(
    "/admin/appointments/<int:appointment_id>/confirm",
    methods=["POST"]
)
def confirm_appointment(appointment_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        # -------------------------------------------------
        # GET APPOINTMENT
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                id,
                patient_id,
                clinic_id,
                status
            FROM appointments
            WHERE id = %s
        """, (appointment_id,))

        appointment_data = cursor.fetchone()

        if appointment_data is None:

            flash("Appointment not found.")

            return redirect(
                url_for("admin.appointments")
            )


        # -------------------------------------------------
        # CHECK CURRENT STATUS
        # -------------------------------------------------

        if appointment_data["status"] == "cancelled":

            flash(
                "A cancelled appointment cannot be confirmed."
            )

            return redirect(
                url_for("admin.appointments")
            )


        if appointment_data["status"] == "confirmed":

            flash(
                "This appointment is already confirmed."
            )

            return redirect(
                url_for("admin.appointments")
            )


        # -------------------------------------------------
        # CHECK IF QUEUE ENTRY ALREADY EXISTS
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                id,
                queue_number,
                status
            FROM queue
            WHERE appointment_id = %s
        """, (appointment_id,))

        existing_queue = cursor.fetchone()


        if existing_queue:

            # Appointment is already connected
            # to a queue entry.

            cursor.execute("""
                UPDATE appointments
                SET status = 'confirmed'
                WHERE id = %s
            """, (appointment_id,))

            connection.commit()

            flash(
                f"Appointment confirmed. "
                f"Queue number: Q{existing_queue['queue_number']}"
            )

            return redirect(
                url_for("admin.appointments")
            )


        # -------------------------------------------------
        # GET NEXT QUEUE NUMBER FOR THIS CLINIC
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                COALESCE(MAX(queue_number), 0) + 1
                AS next_queue_number
            FROM queue
            WHERE clinic_id = %s
        """, (
            appointment_data["clinic_id"],
        ))

        queue_result = cursor.fetchone()

        next_queue_number = queue_result[
            "next_queue_number"
        ]


        # -------------------------------------------------
        # CONFIRM APPOINTMENT
        # -------------------------------------------------

        cursor.execute("""
            UPDATE appointments
            SET status = 'confirmed'
            WHERE id = %s
        """, (
            appointment_id,
        ))


        # -------------------------------------------------
        # CREATE QUEUE ENTRY
        # -------------------------------------------------

        cursor.execute("""
            INSERT INTO queue
            (
                patient_id,
                clinic_id,
                appointment_id,
                queue_number,
                status
            )
            VALUES
            (
                %s,
                %s,
                %s,
                %s,
                'waiting'
            )
        """, (
            appointment_data["patient_id"],
            appointment_data["clinic_id"],
            appointment_id,
            next_queue_number
        ))


        # -------------------------------------------------
        # SAVE EVERYTHING
        # -------------------------------------------------

        connection.commit()


        flash(
            f"Appointment confirmed successfully. "
            f"Patient received Q{next_queue_number}."
        )


        return redirect(
            url_for("admin.appointments")
        )


    except Exception as error:

        connection.rollback()

        print(
            "CONFIRM APPOINTMENT + QUEUE ERROR:",
            error
        )

        return (
            "CONFIRM APPOINTMENT + QUEUE ERROR: "
            + str(error)
        )


    finally:

        cursor.close()
        connection.close()


# =========================================================
# CANCEL APPOINTMENT
# =========================================================

@admin.route("/admin/appointments/<int:appointment_id>/cancel", methods=["POST"])
def cancel_appointment(appointment_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT id, status
            FROM appointments
            WHERE id = %s
        """, (appointment_id,))

        appointment = cursor.fetchone()

        if appointment is None:
            flash("Appointment not found.")
            return redirect(url_for("admin.appointments"))

        cursor.execute("""
            UPDATE appointments
            SET status = 'cancelled'
            WHERE id = %s
        """, (appointment_id,))

        connection.commit()

        flash("Appointment cancelled successfully.")

        return redirect(
            url_for("admin.appointments")
        )

    except Exception as error:

        connection.rollback()

        print(
            "CANCEL APPOINTMENT ERROR:",
            error
        )

        return f"CANCEL APPOINTMENT ERROR: {error}"

    finally:

        cursor.close()
        connection.close()