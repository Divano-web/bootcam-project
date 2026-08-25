from flask import Flask, render_template

from database.db import initialize_database

from routes.auth import auth
from routes.patient import patient
from routes.doctor import doctor
from routes.appointment import appointment
from routes.queue import queue
from routes.doctor_queue import doctor_queue
from routes.appointment import appointment
from routes.admin import admin
from routes.ai import ai
from translations import TRANSLATIONS
from flask import Flask, session
from dotenv import load_dotenv
load_dotenv()





app = Flask(__name__)
@app.context_processor
def inject_translations():

    language = session.get("language", "English")

    translations = TRANSLATIONS.get(
        language,
        TRANSLATIONS["English"]
    )

    return {
        "t": translations
    }

app.config["SECRET_KEY"] = "clinicqueue-development-key"


initialize_database()


app.register_blueprint(auth)
app.register_blueprint(patient)
app.register_blueprint(doctor)
app.register_blueprint(queue)
app.register_blueprint(doctor_queue)
app.register_blueprint(appointment)
app.register_blueprint(admin)
app.register_blueprint(ai)

@app.route("/")
def home():
    return render_template("welcome.html")
if __name__ == "__main__":
    app.run(debug=True)