from flask import Blueprint, render_template, session, redirect, url_for

from translations import TRANSLATIONS


patient = Blueprint("patient", __name__)


@patient.route("/patient/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "patient":
        return redirect(url_for("auth.login"))

    language = session.get("language", "English")

    if language not in TRANSLATIONS:
        language = "English"

    t = TRANSLATIONS[language]

    return render_template(
        "patient/dashboard.html",
        name=session.get("full_name"),
        t=t
    )