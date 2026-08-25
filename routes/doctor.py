from flask import Blueprint, render_template, session, redirect, url_for
from database.db import get_db_connection


doctor = Blueprint("doctor", __name__)


@doctor.route("/doctor/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "doctor":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        # Get doctor information
        cursor.execute("""
            SELECT
                doctors.id,
                doctors.clinic_id,
                doctors.specialization,
                users.full_name
            FROM doctors
            INNER JOIN users
                ON doctors.user_id = users.id
            WHERE doctors.user_id = %s
        """, (session["user_id"],))

        doctor_data = cursor.fetchone()

        if doctor_data is None:
            return "Doctor profile not found."

        doctor_id = doctor_data["id"]
        clinic_id = doctor_data["clinic_id"]

        # Get appointments for this doctor
        cursor.execute("""
            SELECT
                appointments.id,
                appointments.appointment_date,
                appointments.appointment_time,
                appointments.reason,
                appointments.status,
                users.full_name AS patient_name
            FROM appointments
            INNER JOIN users
                ON appointments.patient_id = users.id
            WHERE appointments.doctor_id = %s
            ORDER BY
                appointments.appointment_date ASC,
                appointments.appointment_time ASC
        """, (doctor_id,))

        appointments = cursor.fetchall()

        # Appointment statistics
        total_appointments = len(appointments)

        pending_count = sum(
            1 for a in appointments
            if a["status"] == "pending"
        )

        confirmed_count = sum(
            1 for a in appointments
            if a["status"] == "confirmed"
        )

        completed_count = sum(
            1 for a in appointments
            if a["status"] == "completed"
        )

        # Current queue
        cursor.execute("""
            SELECT
                queue.id,
                queue.queue_number,
                queue.status,
                users.full_name AS patient_name
            FROM queue
            INNER JOIN users
                ON queue.patient_id = users.id
            WHERE queue.clinic_id = %s
            AND queue.status IN (
                'waiting',
                'called',
                'serving'
            )
            ORDER BY queue.queue_number ASC
        """, (clinic_id,))

        queue_entries = cursor.fetchall()

        return render_template(
            "doctor/dashboard.html",
            doctor=doctor_data,
            appointments=appointments,
            queue_entries=queue_entries,
            total_appointments=total_appointments,
            pending_count=pending_count,
            confirmed_count=confirmed_count,
            completed_count=completed_count
        )

    except Exception as error:

        print("DOCTOR DASHBOARD ERROR:", error)

        return f"DOCTOR DASHBOARD ERROR: {error}"

    finally:

        cursor.close()
        connection.close()