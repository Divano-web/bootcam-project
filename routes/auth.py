from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

from database.db import get_db_connection


auth = Blueprint("auth", __name__)


# =========================================================
# REGISTER
# =========================================================

@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return render_template("register.html")

    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    password = request.form.get("password", "")
    role = request.form.get("role", "patient").strip().lower()

    if not full_name or not email or not password:
        flash("Please fill in all required fields.")
        return redirect(url_for("auth.register"))

    # Only patient and doctor can register through
    # the public registration page.
    if role not in ["patient", "doctor"]:
        role = "patient"

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.")
        return redirect(url_for("auth.register"))

    cursor = connection.cursor(dictionary=True)

    try:

        # Check if email already exists
        cursor.execute(
            """
            SELECT id
            FROM users
            WHERE email = %s
            """,
            (email,)
        )

        if cursor.fetchone():
            flash("Email already registered.")
            return redirect(url_for("auth.register"))

        # Hash password
        password_hash = generate_password_hash(password)

        # Create user
        cursor.execute(
            """
            INSERT INTO users
            (
                full_name,
                email,
                phone,
                password_hash,
                role
            )
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                full_name,
                email,
                phone,
                password_hash,
                role
            )
        )

        user_id = cursor.lastrowid

        # =============================================
        # CREATE DOCTOR PROFILE
        # =============================================

        if role == "doctor":

            cursor.execute(
                """
                SELECT id
                FROM clinics
                LIMIT 1
                """
            )

            clinic = cursor.fetchone()

            if clinic is None:

                connection.rollback()

                flash("No clinic exists. Please create a clinic first.")

                return redirect(
                    url_for("auth.register")
                )

            specialization = request.form.get(
                "specialization",
                "General Medicine"
            ).strip()

            if not specialization:
                specialization = "General Medicine"

            cursor.execute(
                """
                INSERT INTO doctors
                (
                    user_id,
                    clinic_id,
                    specialization,
                    available
                )
                VALUES (%s, %s, %s, TRUE)
                """,
                (
                    user_id,
                    clinic["id"],
                    specialization
                )
            )

        connection.commit()

        flash("Registration successful. Please log in.")

        return redirect(
            url_for("auth.login")
        )

    except Exception as error:

        connection.rollback()

        print("REGISTRATION ERROR:", error)

        flash("Registration failed.")

        return redirect(
            url_for("auth.register")
        )

    finally:

        cursor.close()
        connection.close()


# =========================================================
# LOGIN
# =========================================================

@auth.route("/login", methods=["GET", "POST"])
def login():

    # Open login page
    if request.method == "GET":
        return render_template("login.html")


    # =============================================
    # GET LOGIN INFORMATION
    # =============================================

    email = request.form.get(
        "email",
        ""
    ).strip().lower()

    password = request.form.get(
        "password",
        ""
    )

    selected_role = request.form.get(
        "role",
        ""
    ).strip().lower()


    # =============================================
    # VALIDATE FORM
    # =============================================

    if not email or not password or not selected_role:

        flash(
            "Please enter your email, password and select Patient or Doctor."
        )

        return redirect(
            url_for("auth.login")
        )


    # Only these two roles can be selected
    # from the public login page.
    if selected_role not in ["patient", "doctor"]:

        flash(
            "Please select Patient or Doctor."
        )

        return redirect(
            url_for("auth.login")
        )


    # =============================================
    # DATABASE CONNECTION
    # =============================================

    connection = get_db_connection()

    if connection is None:

        flash("Database connection failed.")

        return redirect(
            url_for("auth.login")
        )

    cursor = connection.cursor(dictionary=True)


    try:

        # =============================================
        # FIND USER BY EMAIL
        # =============================================

        cursor.execute(
            """
            SELECT
                id,
                full_name,
                email,
                password_hash,
                role
            FROM users
            WHERE email = %s
            """,
            (email,)
        )

        user = cursor.fetchone()


        # =============================================
        # EMAIL DOES NOT EXIST
        # =============================================

        if user is None:

            if selected_role == "patient":

                flash(
                    "No patient account exists under this email."
                )

            else:

                flash(
                    "No doctor account exists under this email."
                )

            return redirect(
                url_for("auth.login")
            )


        # =============================================
        # ADMIN ACCOUNT
        #
        # ADMIN IS THE EXCEPTION:
        # An admin can enter their credentials from
        # either the Patient or Doctor login selection.
        # =============================================

        if user["role"] == "admin":

            # Check admin password first
            if not check_password_hash(
                user["password_hash"],
                password
            ):

                flash(
                    "Incorrect password."
                )

                return redirect(
                    url_for("auth.login")
                )

            # Admin login successful
            session.clear()

            session["user_id"] = user["id"]

            session["full_name"] = user["full_name"]

            session["email"] = user["email"]

            session["role"] = "admin"

            return redirect(
                url_for("admin.dashboard")
            )


        # =============================================
        # CHECK ACCOUNT TYPE
        # =============================================

        if user["role"] != selected_role:

            if selected_role == "patient":

                flash(
                    "This email belongs to a doctor account. "
                    "Please select Doctor."
                )

            elif selected_role == "doctor":

                flash(
                    "This email belongs to a patient account. "
                    "Please select Patient."
                )

            return redirect(
                url_for("auth.login")
            )


        # =============================================
        # CHECK PASSWORD
        # =============================================

        if not check_password_hash(
            user["password_hash"],
            password
        ):

            flash(
                "Incorrect password."
            )

            return redirect(
                url_for("auth.login")
            )


        # =============================================
        # LOGIN SUCCESSFUL
        # =============================================

        session.clear()

        session["user_id"] = user["id"]

        session["full_name"] = user["full_name"]

        session["email"] = user["email"]

        session["role"] = user["role"]


        # =============================================
        # PATIENT
        # =============================================

        if user["role"] == "patient":

            return redirect(
                url_for("patient.dashboard")
            )


        # =============================================
        # DOCTOR
        # =============================================

        if user["role"] == "doctor":

            return redirect(
                url_for("doctor.dashboard")
            )


        # =============================================
        # SAFETY FALLBACK
        # =============================================

        session.clear()

        flash(
            "Unknown account type."
        )

        return redirect(
            url_for("auth.login")
        )


    except Exception as error:

        print(
            "LOGIN ERROR:",
            error
        )

        flash(
            "Login failed."
        )

        return redirect(
            url_for("auth.login")
        )


    finally:

        cursor.close()

        connection.close()


# =========================================================
# LOGOUT
# =========================================================

@auth.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("auth.login")
    )


@auth.route("/change-language", methods=["POST"])
def change_language():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    language = request.form.get("language", "English")

    if language not in ["English", "French", "Pidgin"]:
        language = "English"

    session["language"] = language

    connection = get_db_connection()

    if connection is not None:

        cursor = connection.cursor()

        try:

            cursor.execute(
                """
                UPDATE users
                SET language = %s
                WHERE id = %s
                """,
                (
                    language,
                    session["user_id"]
                )
            )

            connection.commit()

        except Exception as error:

            connection.rollback()

            print("LANGUAGE ERROR:", error)

        finally:

            cursor.close()
            connection.close()

    return redirect(request.referrer or url_for("patient.dashboard"))