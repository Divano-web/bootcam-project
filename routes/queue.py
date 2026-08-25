from flask import Blueprint, render_template, redirect, url_for, session, flash
from database.db import get_db_connection


queue = Blueprint("queue", __name__)


# =====================================================
# JOIN QUEUE
# =====================================================

@queue.route("/queue/join/<int:appointment_id>", methods=["POST"])
def join_queue(appointment_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "patient":
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        # Get the patient's confirmed appointment
        cursor.execute("""
            SELECT
                id,
                patient_id,
                clinic_id,
                status
            FROM appointments
            WHERE id = %s
            AND patient_id = %s
        """, (
            appointment_id,
            session["user_id"]
        ))

        appointment = cursor.fetchone()

        if appointment is None:
            flash("Appointment not found.")
            return redirect(
                url_for("appointment.my_appointments")
            )

        if appointment["status"] != "confirmed":
            flash("Only confirmed appointments can join the queue.")
            return redirect(
                url_for("appointment.my_appointments")
            )

        # Check if this appointment is already in the queue
        cursor.execute("""
            SELECT id
            FROM queue
            WHERE appointment_id = %s
        """, (appointment_id,))

        existing_queue = cursor.fetchone()

        if existing_queue is not None:

            return redirect(
                url_for(
                    "queue.view_queue",
                    queue_id=existing_queue["id"]
                )
            )

        # Find the next queue number for this clinic
        cursor.execute("""
            SELECT COALESCE(MAX(queue_number), 0) + 1 AS next_number
            FROM queue
            WHERE clinic_id = %s
            AND DATE(joined_at) = CURDATE()
        """, (appointment["clinic_id"],))

        number_data = cursor.fetchone()

        next_number = number_data["next_number"]

        # Create queue entry
        cursor.execute("""
            INSERT INTO queue
            (
                patient_id,
                clinic_id,
                appointment_id,
                queue_number,
                status
            )
            VALUES (%s, %s, %s, %s, 'waiting')
        """, (
            session["user_id"],
            appointment["clinic_id"],
            appointment_id,
            next_number
        ))

        connection.commit()

        queue_id = cursor.lastrowid

        flash(
            f"You joined the queue. Your number is Q{next_number:03d}."
        )

        return redirect(
            url_for(
                "queue.view_queue",
                queue_id=queue_id
            )
        )

    except Exception as error:

        connection.rollback()

        print("JOIN QUEUE ERROR:", error)

        return f"JOIN QUEUE ERROR: {error}"

    finally:

        cursor.close()
        connection.close()


# =====================================================
# VIEW QUEUE
# =====================================================

@queue.route("/queue/<int:queue_id>")
def view_queue(queue_id):

    if "user_id" not in session:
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
                        clinics.name AS clinic_name
                    FROM queue
                    INNER JOIN clinics
                        ON queue.clinic_id = clinics.id
                    WHERE queue.id = %s
                """, (queue_id,))

        queue_data = cursor.fetchone()

        if queue_data is None:
            return "Queue entry not found."

        # Make sure the queue belongs to this patient
        if queue_data["patient_id"] != session["user_id"]:
            return "This queue does not belong to you."

        return render_template(
            "patient/queue.html",
            queue=queue_data
        )

    except Exception as error:

        print("QUEUE DISPLAY ERROR:", error)

        return f"QUEUE ERROR: {error}"

    finally:

        cursor.close()
        connection.close()