from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database.db import get_db_connection


appointment = Blueprint("appointment", __name__)


@appointment.route("/book", methods=["GET", "POST"])
def book():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                doctors.id,
                users.full_name,
                doctors.specialization
            FROM doctors
            INNER JOIN users
                ON doctors.user_id = users.id
            WHERE doctors.available = TRUE
            ORDER BY users.full_name
        """)

        doctors = cursor.fetchall()

        if request.method == "GET":

            return render_template(
                "patient/book.html",
                doctors=doctors
            )

        doctor_id = request.form.get("doctor_id")
        appointment_date = request.form.get("appointment_date")
        appointment_time = request.form.get("appointment_time")
        reason = request.form.get("reason", "").strip()

        if not doctor_id:
            flash("Please select a doctor.")
            return redirect(url_for("appointment.book"))

        if not appointment_date:
            flash("Please select an appointment date.")
            return redirect(url_for("appointment.book"))

        if not appointment_time:
            flash("Please select an appointment time.")
            return redirect(url_for("appointment.book"))

        cursor.execute("""
            SELECT clinic_id
            FROM doctors
            WHERE id = %s
            AND available = TRUE
        """, (doctor_id,))

        doctor_data = cursor.fetchone()

        if doctor_data is None:
            flash("The selected doctor is unavailable.")
            return redirect(url_for("appointment.book"))

        clinic_id = doctor_data["clinic_id"]

        cursor.execute("""
            SELECT id
            FROM appointments
            WHERE doctor_id = %s
            AND appointment_date = %s
            AND appointment_time = %s
            AND status IN ('pending', 'confirmed')
        """, (
            doctor_id,
            appointment_date,
            appointment_time
        ))

        existing = cursor.fetchone()

        if existing:
            flash("This doctor already has an appointment at that time.")
            return redirect(url_for("appointment.book"))

        cursor.execute("""
            INSERT INTO appointments
            (
                patient_id,
                doctor_id,
                clinic_id,
                appointment_date,
                appointment_time,
                reason
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            session["user_id"],
            doctor_id,
            clinic_id,
            appointment_date,
            appointment_time,
            reason
        ))

        connection.commit()

        flash("Appointment booked successfully.")

        return redirect(
            url_for("appointment.my_appointments")
        )

    except Exception as error:

        connection.rollback()

        print("APPOINTMENT ERROR:", error)

        flash("Could not book appointment.")

        return redirect(
            url_for("appointment.book")
        )

    finally:

        cursor.close()
        connection.close()


@appointment.route("/appointments")
def my_appointments():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                a.id,
                a.appointment_date,
                a.appointment_time,
                a.reason,
                a.status,

                u.full_name AS doctor_name,

                d.specialization,

                c.name AS clinic_name

            FROM appointments AS a

            INNER JOIN doctors AS d
                ON a.doctor_id = d.id

            INNER JOIN users AS u
                ON d.user_id = u.id

            INNER JOIN clinics AS c
                ON a.clinic_id = c.id

            WHERE a.patient_id = %s

            ORDER BY
                a.appointment_date ASC,
                a.appointment_time ASC
        """, (session["user_id"],))

        appointments = cursor.fetchall()

        return render_template(
            "patient/appointments.html",
            appointments=appointments
        )

    except Exception as error:

        print("MY APPOINTMENTS ERROR:", error)

        return f"MY APPOINTMENTS ERROR: {error}"

    finally:

        cursor.close()
        connection.close()