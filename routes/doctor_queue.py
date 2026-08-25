from flask import Blueprint, render_template, session, redirect, url_for, flash
from database.db import get_db_connection


doctor_queue = Blueprint("doctor_queue", __name__)


# =========================================================
# DOCTOR QUEUE
# =========================================================

@doctor_queue.route("/doctor/queue")
def queue_home():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "doctor":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        # Get doctor's clinic
        cursor.execute("""
            SELECT clinic_id
            FROM doctors
            WHERE user_id = %s
        """, (session["user_id"],))

        doctor = cursor.fetchone()

        if doctor is None:
            return "Doctor profile not found."

        # Get active queue
        cursor.execute("""
            SELECT
                queue.id,
                queue.patient_id,
                queue.appointment_id,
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
        """, (doctor["clinic_id"],))

        queue_entries = cursor.fetchall()

        return render_template(
            "doctor/queue.html",
            queue_entries=queue_entries
        )

    except Exception as error:

        print("DOCTOR QUEUE ERROR:", error)

        return f"DOCTOR QUEUE ERROR: {error}"

    finally:

        cursor.close()
        connection.close()


# =========================================================
# CALL NEXT PATIENT
# =========================================================

@doctor_queue.route(
    "/doctor/queue/call-next",
    methods=["POST"]
)
def call_next():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "doctor":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        # Get doctor's clinic
        cursor.execute("""
            SELECT clinic_id
            FROM doctors
            WHERE user_id = %s
        """, (session["user_id"],))

        doctor = cursor.fetchone()

        if doctor is None:
            return "Doctor profile not found."

        clinic_id = doctor["clinic_id"]


        # Make sure doctor isn't already serving someone
        cursor.execute("""
            SELECT id
            FROM queue
            WHERE clinic_id = %s
            AND status = 'serving'
            LIMIT 1
        """, (clinic_id,))

        current_patient = cursor.fetchone()

        if current_patient:

            flash(
                "You must complete the current consultation first."
            )

            return redirect(
                url_for("doctor_queue.queue_home")
            )


        # Find next waiting patient
        cursor.execute("""
            SELECT
                id,
                queue_number
            FROM queue

            WHERE clinic_id = %s
            AND status = 'waiting'

            ORDER BY queue_number ASC

            LIMIT 1
        """, (clinic_id,))

        patient = cursor.fetchone()

        if patient is None:

            flash("No patients are waiting.")

            return redirect(
                url_for("doctor_queue.queue_home")
            )


        # Call patient
        cursor.execute("""
            UPDATE queue

            SET status = 'called'

            WHERE id = %s
            AND clinic_id = %s
            AND status = 'waiting'
        """, (
            patient["id"],
            clinic_id
        ))

        connection.commit()


        flash(
            "Patient Q{:03d} has been called.".format(
                patient["queue_number"]
            )
        )

        return redirect(
            url_for("doctor_queue.queue_home")
        )

    except Exception as error:

        connection.rollback()

        print(
            "CALL NEXT ERROR:",
            error
        )

        return f"CALL NEXT ERROR: {error}"

    finally:

        cursor.close()
        connection.close()


# =========================================================
# START CONSULTATION
# =========================================================

@doctor_queue.route(
    "/doctor/queue/start/<int:queue_id>",
    methods=["POST"]
)
def start_consultation(queue_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "doctor":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        # Get doctor's clinic
        cursor.execute("""
            SELECT clinic_id
            FROM doctors
            WHERE user_id = %s
        """, (session["user_id"],))

        doctor = cursor.fetchone()

        if doctor is None:
            return "Doctor profile not found."

        clinic_id = doctor["clinic_id"]


        # Make sure the queue belongs to this clinic
        cursor.execute("""
            SELECT
                id,
                queue_number,
                status
            FROM queue
            WHERE id = %s
            AND clinic_id = %s
        """, (
            queue_id,
            clinic_id
        ))

        queue_entry = cursor.fetchone()

        if queue_entry is None:

            flash("Queue entry not found.")

            return redirect(
                url_for("doctor_queue.queue_home")
            )


        if queue_entry["status"] != "called":

            flash(
                "Only a called patient can start consultation."
            )

            return redirect(
                url_for("doctor_queue.queue_home")
            )


        # Start consultation
        cursor.execute("""
            UPDATE queue

            SET status = 'serving'

            WHERE id = %s
            AND clinic_id = %s
            AND status = 'called'
        """, (
            queue_id,
            clinic_id
        ))

        connection.commit()


        flash(
            "Consultation started for Q{:03d}.".format(
                queue_entry["queue_number"]
            )
        )

        return redirect(
            url_for("doctor_queue.queue_home")
        )

    except Exception as error:

        connection.rollback()

        print(
            "START CONSULTATION ERROR:",
            error
        )

        return f"START CONSULTATION ERROR: {error}"

    finally:

        cursor.close()
        connection.close()


# =========================================================
# COMPLETE CONSULTATION
# =========================================================

@doctor_queue.route(
    "/doctor/queue/complete/<int:queue_id>",
    methods=["POST"]
)
def complete_consultation(queue_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "doctor":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        # Get doctor's clinic
        cursor.execute("""
            SELECT clinic_id
            FROM doctors
            WHERE user_id = %s
        """, (session["user_id"],))

        doctor = cursor.fetchone()

        if doctor is None:
            return "Doctor profile not found."

        clinic_id = doctor["clinic_id"]


        # Verify queue belongs to doctor's clinic
        cursor.execute("""
            SELECT
                id,
                queue_number,
                status
            FROM queue
            WHERE id = %s
            AND clinic_id = %s
        """, (
            queue_id,
            clinic_id
        ))

        queue_entry = cursor.fetchone()

        if queue_entry is None:

            flash("Queue entry not found.")

            return redirect(
                url_for("doctor_queue.queue_home")
            )


        if queue_entry["status"] != "serving":

            flash(
                "This patient is not currently being served."
            )

            return redirect(
                url_for("doctor_queue.queue_home")
            )


        # Complete consultation
        cursor.execute("""
            UPDATE queue

            SET status = 'completed'

            WHERE id = %s
            AND clinic_id = %s
            AND status = 'serving'
        """, (
            queue_id,
            clinic_id
        ))

        connection.commit()


        flash(
            "Consultation completed for Q{:03d}.".format(
                queue_entry["queue_number"]
            )
        )

        return redirect(
            url_for("doctor_queue.queue_home")
        )

    except Exception as error:

        connection.rollback()

        print(
            "COMPLETE CONSULTATION ERROR:",
            error
        )

        return f"COMPLETE CONSULTATION ERROR: {error}"

    finally:

        cursor.close()
        connection.close()