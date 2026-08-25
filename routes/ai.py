from flask import Blueprint, request, jsonify, session, render_template
from database.db import get_db_connection
from mistralai.client import Mistral
import os
import json
from datetime import datetime


# =========================================================
# CLINICQUEUE AI
# =========================================================

ai = Blueprint("ai", __name__, url_prefix="/ai")


# =========================================================
# MISTRAL CONFIGURATION
# =========================================================

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

MISTRAL_MODEL = os.getenv(
    "MISTRAL_MODEL",
    "mistral-large-latest"
)


if MISTRAL_API_KEY:

    mistral_client = Mistral(
        api_key=MISTRAL_API_KEY
    )

else:

    mistral_client = None


# =========================================================
# SYSTEM PROMPT
# =========================================================

SYSTEM_PROMPT = """
You are ClinicQueue AI, the official virtual health assistant
for the ClinicQueue healthcare platform in Cameroon.

Your job is to help patients with:

1. General health information.
2. Understanding common symptoms.
3. Basic health education.
4. Preparing for a clinic consultation.
5. Understanding how ClinicQueue works.
6. Finding available doctors and clinic information.
7. Helping patients book appointments.
8. Helping logged-in patients understand their appointments.
9. Helping logged-in patients understand their queue status.

IMPORTANT MEDICAL SAFETY RULES:

- You are NOT a doctor.
- Never claim to diagnose a disease with certainty.
- Do not tell a patient that they definitely have a disease.
- Give general educational information only.
- Encourage the patient to consult a qualified healthcare professional
  when appropriate.
- If the patient describes potentially life-threatening symptoms,
  clearly advise them to seek urgent medical attention.
- Do not recommend dangerous treatments.
- Do not give unsafe prescription medication instructions.
- Never tell a patient to ignore severe symptoms.

EMERGENCY EXAMPLES:

If someone describes symptoms such as:

- severe difficulty breathing
- unconsciousness
- severe chest pain
- severe bleeding
- seizure
- sudden weakness/paralysis
- severe allergic reaction
- poisoning
- suicidal thoughts or immediate danger

tell them to seek urgent medical care immediately.

LANGUAGE:

The patient may speak:

- English
- French
- Cameroonian Pidgin English

Always answer in the language the patient is using.

If the patient explicitly requests English, French or Pidgin,
answer in that language.

STYLE:

- Be friendly.
- Be respectful.
- Keep answers understandable.
- Avoid unnecessary medical jargon.
- Use short sections and bullet points when useful.
- Do not overwhelm the patient.

CLINICQUEUE:

ClinicQueue is a clinic appointment and remote queue-management
system.

Patients can:

- book appointments
- view appointments
- join a queue after an appointment is confirmed
- monitor their queue status

IMPORTANT:

Never invent:

- doctors
- clinics
- appointment dates
- appointment times
- queue numbers
- availability

Only use information supplied by the application.

APPOINTMENT BOOKING:

When a patient wants to book an appointment, help them provide:

- doctor
- appointment date
- appointment time
- reason for consultation

If information is missing, ask for the missing information.

Do not claim that an appointment has been booked unless the
application confirms the booking.
"""


# =========================================================
# AI PAGE
# =========================================================

@ai.route("/", methods=["GET"])
def ai_page():

    return render_template(
        "ai.html"
    )


# =========================================================
# SESSION CONVERSATION
# =========================================================

def get_conversation():

    conversation = session.get(
        "ai_conversation",
        []
    )

    if not isinstance(conversation, list):

        conversation = []

    return conversation


def save_conversation(conversation):

    conversation = conversation[-20:]

    session["ai_conversation"] = conversation

    session.modified = True


# =========================================================
# LANGUAGE
# =========================================================

def get_language():

    language = session.get(
        "language",
        "English"
    )

    if language not in [
        "English",
        "French",
        "Pidgin"
    ]:

        language = "English"

    return language


# =========================================================
# DATABASE HELPERS
# =========================================================

def get_available_doctors():

    connection = get_db_connection()

    if connection is None:

        return []

    cursor = connection.cursor(
        dictionary=True
    )

    try:

        cursor.execute(
            """
            SELECT
                doctors.id,
                users.full_name,
                doctors.specialization,
                doctors.available,
                clinics.name AS clinic_name,
                clinics.address
            FROM doctors

            INNER JOIN users
                ON doctors.user_id = users.id

            INNER JOIN clinics
                ON doctors.clinic_id = clinics.id

            WHERE doctors.available = TRUE

            ORDER BY users.full_name
            """
        )

        return cursor.fetchall()

    except Exception as error:

        print(
            "AI DOCTOR LOOKUP ERROR:",
            error
        )

        return []

    finally:

        cursor.close()
        connection.close()


# =========================================================
# GET PATIENT APPOINTMENTS
# =========================================================

def get_patient_appointments():

    if "user_id" not in session:

        return []

    if session.get("role") != "patient":

        return []

    connection = get_db_connection()

    if connection is None:

        return []

    cursor = connection.cursor(
        dictionary=True
    )

    try:

        cursor.execute(
            """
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
            """,
            (
                session["user_id"],
            )
        )

        return cursor.fetchall()

    except Exception as error:

        print(
            "AI APPOINTMENT LOOKUP ERROR:",
            error
        )

        return []

    finally:

        cursor.close()
        connection.close()


# =========================================================
# GET PATIENT QUEUE
# =========================================================

def get_patient_queue():

    if "user_id" not in session:

        return []

    if session.get("role") != "patient":

        return []

    connection = get_db_connection()

    if connection is None:

        return []

    cursor = connection.cursor(
        dictionary=True
    )

    try:

        cursor.execute(
            """
            SELECT
                q.id,
                q.queue_number,
                q.status,
                q.joined_at,

                c.name AS clinic_name

            FROM queue AS q

            INNER JOIN clinics AS c
                ON q.clinic_id = c.id

            WHERE q.patient_id = %s

            ORDER BY q.joined_at DESC
            """,
            (
                session["user_id"],
            )
        )

        return cursor.fetchall()

    except Exception as error:

        print(
            "AI QUEUE LOOKUP ERROR:",
            error
        )

        return []

    finally:

        cursor.close()
        connection.close()


# =========================================================
# GET CLINICS
# =========================================================

def get_clinics():

    connection = get_db_connection()

    if connection is None:

        return []

    cursor = connection.cursor(
        dictionary=True
    )

    try:

        cursor.execute(
            """
            SELECT
                id,
                name,
                address,
                phone
            FROM clinics
            ORDER BY name
            """
        )

        return cursor.fetchall()

    except Exception as error:

        print(
            "AI CLINIC LOOKUP ERROR:",
            error
        )

        return []

    finally:

        cursor.close()
        connection.close()


# =========================================================
# APPLICATION CONTEXT
# =========================================================

def build_application_context():

    context = {

        "current_date":
            datetime.now().strftime("%Y-%m-%d"),

        "language":
            get_language(),

        "available_doctors":
            [],

        "clinics":
            []

    }


    context["available_doctors"] = (
        get_available_doctors()
    )


    context["clinics"] = (
        get_clinics()
    )


    if (
        "user_id" in session
        and session.get("role") == "patient"
    ):

        context["patient_logged_in"] = True

        context["patient_name"] = session.get(
            "full_name",
            "Patient"
        )

        context["appointments"] = (
            get_patient_appointments()
        )

        context["queue"] = (
            get_patient_queue()
        )

    else:

        context["patient_logged_in"] = False


    return context


# =========================================================
# SERIALIZE DATA
# =========================================================

def serialize_context(data):

    try:

        return json.dumps(
            data,
            default=str,
            ensure_ascii=False
        )

    except Exception:

        return "{}"


# =========================================================
# AI CHAT
# =========================================================

@ai.route("/chat", methods=["POST"])
def chat():

    # -----------------------------------------------------
    # CHECK MISTRAL
    # -----------------------------------------------------

    if mistral_client is None:

        return jsonify({

            "success": False,

            "message":
                "ClinicQueue AI is not configured yet. "
                "Please add MISTRAL_API_KEY to your .env file."

        }), 500


    # -----------------------------------------------------
    # GET MESSAGE
    # -----------------------------------------------------

    data = request.get_json(
        silent=True
    ) or {}


    user_message = str(
        data.get("message", "")
    ).strip()


    if not user_message:

        return jsonify({

            "success": False,

            "message":
                "Please enter a message."

        }), 400


    if len(user_message) > 3000:

        return jsonify({

            "success": False,

            "message":
                "Your message is too long. "
                "Please keep it below 3000 characters."

        }), 400


    # -----------------------------------------------------
    # BUILD APPLICATION CONTEXT
    # -----------------------------------------------------

    application_context = (
        build_application_context()
    )


    context_text = (
        serialize_context(
            application_context
        )
    )


    # -----------------------------------------------------
    # CONVERSATION
    # -----------------------------------------------------

    conversation = (
        get_conversation()
    )


    messages = [

        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },

        {
            "role": "system",
            "content":
                "CURRENT CLINICQUEUE APPLICATION DATA:\n"
                + context_text
                + "\n\n"
                "This application data is authoritative. "
                "Never invent information."
        }

    ]


    # Previous conversation

    for message in conversation:

        if (

            isinstance(message, dict)

            and message.get("role")
            in ["user", "assistant"]

            and message.get("content")

        ):

            messages.append({

                "role":
                    message["role"],

                "content":
                    message["content"]

            })


    # Current message

    messages.append({

        "role": "user",

        "content": user_message

    })


    # -----------------------------------------------------
    # CALL MISTRAL
    # -----------------------------------------------------

    try:

        response = mistral_client.chat.complete(

            model=MISTRAL_MODEL,

            messages=messages,

            temperature=0.3,

            max_tokens=800

        )


        assistant_message = (

            response
            .choices[0]
            .message
            .content

        )


        if not assistant_message:

            assistant_message = (
                "Sorry, I could not generate a response."
            )


        # -------------------------------------------------
        # SAVE CONVERSATION
        # -------------------------------------------------

        conversation.append({

            "role": "user",

            "content": user_message

        })


        conversation.append({

            "role": "assistant",

            "content": assistant_message

        })


        save_conversation(
            conversation
        )


        return jsonify({

            "success": True,

            "message":
                assistant_message,

            "language":
                get_language()

        })


    except Exception as error:

        print(
            "MISTRAL AI ERROR:",
            error
        )


        return jsonify({

            "success": False,

            "message":
                "Sorry, ClinicQueue AI is temporarily "
                "unavailable. Please try again."

        }), 500


# =========================================================
# BOOK APPOINTMENT THROUGH AI
# =========================================================

@ai.route("/book-appointment", methods=["POST"])
def book_appointment():

    # -----------------------------------------------------
    # ONLY LOGGED-IN PATIENTS
    # -----------------------------------------------------

    if "user_id" not in session:

        return jsonify({

            "success": False,

            "message":
                "Please log in as a patient before booking."

        }), 401


    if session.get("role") != "patient":

        return jsonify({

            "success": False,

            "message":
                "Only patients can book appointments."

        }), 403


    # -----------------------------------------------------
    # GET DATA
    # -----------------------------------------------------

    data = request.get_json(
        silent=True
    ) or {}


    doctor_id = data.get(
        "doctor_id"
    )

    appointment_date = str(
        data.get(
            "appointment_date",
            ""
        )
    ).strip()


    appointment_time = str(
        data.get(
            "appointment_time",
            ""
        )
    ).strip()


    reason = str(
        data.get(
            "reason",
            ""
        )
    ).strip()


    # -----------------------------------------------------
    # VALIDATE
    # -----------------------------------------------------

    if not doctor_id:

        return jsonify({

            "success": False,

            "message":
                "Please select a doctor."

        }), 400


    if not appointment_date:

        return jsonify({

            "success": False,

            "message":
                "Please select an appointment date."

        }), 400


    if not appointment_time:

        return jsonify({

            "success": False,

            "message":
                "Please select an appointment time."

        }), 400


    # -----------------------------------------------------
    # DATABASE
    # -----------------------------------------------------

    connection = get_db_connection()

    if connection is None:

        return jsonify({

            "success": False,

            "message":
                "Database connection failed."

        }), 500


    cursor = connection.cursor(
        dictionary=True
    )


    try:

        # -------------------------------------------------
        # CHECK DOCTOR
        # -------------------------------------------------

        cursor.execute(
            """
            SELECT
                doctors.id,
                doctors.clinic_id,
                doctors.specialization,
                doctors.available,
                users.full_name AS doctor_name,
                clinics.name AS clinic_name

            FROM doctors

            INNER JOIN users
                ON doctors.user_id = users.id

            INNER JOIN clinics
                ON doctors.clinic_id = clinics.id

            WHERE doctors.id = %s

            AND doctors.available = TRUE
            """,
            (
                doctor_id,
            )
        )


        doctor = cursor.fetchone()


        if doctor is None:

            return jsonify({

                "success": False,

                "message":
                    "The selected doctor is unavailable."

            }), 400


        # -------------------------------------------------
        # CHECK DATE
        # -------------------------------------------------

        try:

            selected_date = datetime.strptime(
                appointment_date,
                "%Y-%m-%d"
            ).date()

            today = datetime.now().date()


            if selected_date < today:

                return jsonify({

                    "success": False,

                    "message":
                        "You cannot book an appointment "
                        "for a past date."

                }), 400


        except ValueError:

            return jsonify({

                "success": False,

                "message":
                    "Invalid appointment date."

            }), 400


        # -------------------------------------------------
        # CHECK TIME FORMAT
        # -------------------------------------------------

        try:

            datetime.strptime(
                appointment_time,
                "%H:%M"
            )

        except ValueError:

            return jsonify({

                "success": False,

                "message":
                    "Invalid appointment time."

            }), 400


        # -------------------------------------------------
        # CHECK EXISTING APPOINTMENT
        # -------------------------------------------------

        cursor.execute(
            """
            SELECT id

            FROM appointments

            WHERE doctor_id = %s

            AND appointment_date = %s

            AND appointment_time = %s

            AND status IN (
                'pending',
                'confirmed'
            )
            """,
            (
                doctor_id,
                appointment_date,
                appointment_time
            )
        )


        existing = cursor.fetchone()


        if existing:

            return jsonify({

                "success": False,

                "message":
                    "This doctor already has an appointment "
                    "at that time."

            }), 409


        # -------------------------------------------------
        # CREATE APPOINTMENT
        # -------------------------------------------------

        cursor.execute(
            """
            INSERT INTO appointments
            (
                patient_id,
                doctor_id,
                clinic_id,
                appointment_date,
                appointment_time,
                reason
            )

            VALUES
            (
                %s,
                %s,
                %s,
                %s,
                %s,
                %s
            )
            """,
            (
                session["user_id"],
                doctor["id"],
                doctor["clinic_id"],
                appointment_date,
                appointment_time,
                reason
            )
        )


        connection.commit()


        appointment_id = (
            cursor.lastrowid
        )


        # -------------------------------------------------
        # RESET AI CONTEXT
        # -------------------------------------------------

        session.pop(
            "ai_conversation",
            None
        )


        return jsonify({

            "success": True,

            "message":
                "Appointment booked successfully.",

            "appointment": {

                "id":
                    appointment_id,

                "doctor_name":
                    doctor["doctor_name"],

                "specialization":
                    doctor["specialization"],

                "clinic_name":
                    doctor["clinic_name"],

                "appointment_date":
                    appointment_date,

                "appointment_time":
                    appointment_time,

                "reason":
                    reason,

                "status":
                    "pending"

            }

        })


    except Exception as error:

        connection.rollback()

        print(
            "AI BOOKING ERROR:",
            error
        )


        return jsonify({

            "success": False,

            "message":
                "Could not book the appointment."

        }), 500


    finally:

        cursor.close()

        connection.close()


# =========================================================
# RESET AI CONVERSATION
# =========================================================

@ai.route("/reset", methods=["POST"])
def reset():

    session.pop(
        "ai_conversation",
        None
    )


    return jsonify({

        "success": True,

        "message":
            "Conversation reset."

    })


# =========================================================
# AI INFORMATION
# =========================================================

@ai.route("/info", methods=["GET"])
def info():

    logged_in_patient = (

        "user_id" in session

        and session.get("role")
        == "patient"

    )


    return jsonify({

        "name":
            "ClinicQueue AI",

        "available":
            mistral_client is not None,

        "language":
            get_language(),

        "patient_logged_in":
            logged_in_patient,

        "features": [

            "Health questions",

            "General health education",

            "Doctor information",

            "Clinic information",

            "Appointment assistance",

            "Appointment booking",

            "Patient appointment information",

            "Patient queue information",

            "English",

            "French",

            "Pidgin"

        ]

    })


# =========================================================
# AVAILABLE DOCTORS
# =========================================================

@ai.route("/doctors", methods=["GET"])
def doctors():

    doctors_list = (
        get_available_doctors()
    )


    return jsonify({

        "success":
            True,

        "doctors":
            doctors_list

    })


# =========================================================
# CLINICS
# =========================================================

@ai.route("/clinics", methods=["GET"])
def clinics():

    clinics_list = (
        get_clinics()
    )


    return jsonify({

        "success":
            True,

        "clinics":
            clinics_list

    })


# =========================================================
# PATIENT APPOINTMENTS
# =========================================================

@ai.route("/my-appointments", methods=["GET"])
def my_appointments():

    if "user_id" not in session:

        return jsonify({

            "success":
                False,

            "message":
                "Please log in first."

        }), 401


    if session.get("role") != "patient":

        return jsonify({

            "success":
                False,

            "message":
                "This information is only available to patients."

        }), 403


    appointments = (
        get_patient_appointments()
    )


    return jsonify({

        "success":
            True,

        "appointments":
            appointments

    })


# =========================================================
# PATIENT QUEUE
# =========================================================

@ai.route("/my-queue", methods=["GET"])
def my_queue():

    if "user_id" not in session:

        return jsonify({

            "success":
                False,

            "message":
                "Please log in first."

        }), 401


    if session.get("role") != "patient":

        return jsonify({

            "success":
                False,

            "message":
                "This information is only available to patients."

        }), 403


    queue_entries = (
        get_patient_queue()
    )


    return jsonify({

        "success":
            True,

        "queue":
            queue_entries

    })