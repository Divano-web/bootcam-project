# 🏥 ClinicQueue

## Modern Clinic Appointment & Queue Management System

**ClinicQueue** is a web-based HealthTech platform designed to make clinic appointments and patient queues more organized, accessible, and efficient.

The system connects **patients, doctors, and clinic operations** through a centralized platform.

> **Better healthcare. Less waiting.**

---

## 📌 Table of Contents

* [About the Project](#-about-the-project)
* [Problem Statement](#-problem-statement)
* [Proposed Solution](#-proposed-solution)
* [Objectives](#-objectives)
* [Core Features](#-core-features)
* [System Workflow](#-system-workflow)
* [Patient Workflow](#-patient-workflow)
* [Doctor Workflow](#-doctor-workflow)
* [Appointment & Queue Workflow](#-appointment--queue-workflow)
* [AI Assistant Workflow](#-ai-assistant-workflow)
* [Accessibility Workflow](#-accessibility-workflow)
* [System Architecture](#-system-architecture)
* [Technology Stack](#-technology-stack)
* [Project Structure](#-project-structure)
* [Database Structure](#-database-structure)
* [Installation](#-installation)
* [Configuration](#-configuration)
* [Running the Application](#-running-the-application)
* [Security](#-security)
* [Future Improvements](#-future-improvements)
* [Conclusion](#-conclusion)
* [Author](#-author)

---

# 📖 About the Project

ClinicQueue was developed as a HealthTech solution to improve the way clinics manage appointments and patient queues.

Traditional clinic visits can involve long waiting periods, unclear queue positions, manual appointment management, and repeated communication between patients and clinic staff.

ClinicQueue digitizes this process.

Patients can book appointments remotely, receive queue numbers, and monitor their position while doctors can manage their patient queue and consultation workflow.

The platform also includes an AI assistant and accessibility tools to make the system easier to use for a wider range of patients.

---

# 🚨 Problem Statement

Patients visiting clinics may experience several challenges:

* Long waiting times.
* Unpredictable appointment schedules.
* Crowded waiting rooms.
* Lack of information about queue progress.
* Manual queue management.
* Difficulty communicating with clinic staff.
* Accessibility barriers for users with visual or reading difficulties.

These problems can negatively affect both **patient experience** and **clinic efficiency**.

ClinicQueue addresses these challenges by creating a centralized digital appointment and queue-management system.

---

# 💡 Proposed Solution

ClinicQueue provides a digital workflow that connects the patient and doctor.

Instead of:

```text
Patient
   ↓
Travels to clinic
   ↓
Waits
   ↓
Asks about queue
   ↓
Continues waiting
   ↓
Eventually sees doctor
```

ClinicQueue provides:

```mermaid
flowchart LR
    A[Patient] --> B[Create Account]
    B --> C[Book Appointment]
    C --> D[Appointment Confirmation]
    D --> E[Receive Queue Number]
    E --> F[Monitor Queue]
    F --> G[Patient Called]
    G --> H[Consultation]
    H --> I[Consultation Completed]
```

This gives patients better visibility into their clinic visit.

---

# 🎯 Objectives

ClinicQueue aims to:

1. Digitize clinic appointment management.
2. Reduce unnecessary patient waiting.
3. Provide digital queue numbers.
4. Allow patients to monitor queue progress.
5. Help doctors manage patients efficiently.
6. Improve communication between patients and medical staff.
7. Provide accessible healthcare technology.
8. Provide AI-powered assistance.
9. Create a simple and user-friendly interface.
10. Demonstrate a complete real-world software solution.

---

# 🚀 Core Features

## 👤 Patient Management

Patients can:

* Register an account.
* Log in securely.
* Access their dashboard.
* Book appointments.
* Select available doctors.
* View appointment information.
* Receive queue numbers.
* Monitor queue status.
* Follow consultation progress.

---

## 📅 Appointment Management

The appointment system allows patients to:

* Select a doctor.
* Request an appointment.
* View appointment status.
* Receive confirmation.
* Connect confirmed appointments to the queue system.

---

## 🎫 Digital Queue Management

The queue system provides patients with a digital queue number.

Patients can monitor whether they are:

* Waiting.
* Called.
* Being served.
* Completed.

Doctors can manage the queue by calling patients and progressing them through the consultation workflow.

---

## 👨‍⚕️ Doctor Management

Doctors can:

* Log into their dashboard.
* View the patient queue.
* Call the next patient.
* Start consultations.
* Complete consultations.
* Manage patient flow.

---

# 🔄 System Workflow

The complete ClinicQueue workflow is:

```mermaid
flowchart TD

    A[ClinicQueue] --> B{User Type}

    B -->|Patient| C[Patient Portal]
    B -->|Doctor| D[Doctor Portal]
    B -->|Admin| E[Clinic Management]

    C --> F[Book Appointment]
    F --> G[Appointment Confirmation]
    G --> H[Queue Number]
    H --> I[Monitor Queue]
    I --> J[Patient Called]
    J --> K[Consultation]

    D --> L[View Queue]
    L --> M[Call Next Patient]
    M --> K
    K --> N[Complete Consultation]

    E --> O[Manage Clinic Operations]
```

---

# 👤 Patient Workflow

The patient journey begins with registration and ends with the completion of the consultation.

```mermaid
flowchart TD

    A[Patient Visits ClinicQueue] --> B[Register]
    B --> C[Login]
    C --> D[Patient Dashboard]

    D --> E[Book Appointment]
    E --> F[Select Doctor]
    F --> G[Submit Appointment]

    G --> H{Appointment Status}

    H -->|Pending| I[Wait for Confirmation]
    I --> H

    H -->|Confirmed| J[Receive Queue Number]

    J --> K[View Queue]
    K --> L{Queue Status}

    L -->|Waiting| K
    L -->|Called| M[Go to Consultation]
    M --> N[Consultation]
    N --> O[Completed]
```

---

# 👨‍⚕️ Doctor Workflow

Doctors use a separate workflow for managing patients.

```mermaid
flowchart TD

    A[Doctor Login] --> B[Doctor Dashboard]
    B --> C[View Patient Queue]

    C --> D{Patients Waiting?}

    D -->|No| E[Wait for Patient]
    E --> C

    D -->|Yes| F[Call Next Patient]

    F --> G[Patient Called]
    G --> H[Start Consultation]

    H --> I[Consultation in Progress]
    I --> J[Complete Consultation]

    J --> K[Next Patient]
    K --> C
```

---

# 📅 Appointment & Queue Workflow

Appointments and queues are connected.

```mermaid
flowchart LR

    A[Appointment Request]
    B[Pending]
    C[Confirmed]
    D[Queue Number Generated]
    E[Waiting]
    F[Called]
    G[Serving]
    H[Completed]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

This creates a clear relationship between an appointment and the patient's position in the clinic workflow.

---

# 🤖 AI Assistant Workflow

ClinicQueue includes an AI assistant that users can access from the application interface.

```mermaid
flowchart TD

    A[User Opens ClinicQueue AI] --> B[Enter Question]

    B --> C[JavaScript Request]

    C --> D[Flask AI Endpoint]

    D --> E[AI Service]

    E --> F[Generate Response]

    F --> G[Return Response]

    G --> H[Display Response]

    H --> I{Another Question?}

    I -->|Yes| B
    I -->|No| J[End Conversation]
```

The AI assistant can help with:

* General health information.
* Common symptom questions.
* Appointment guidance.
* ClinicQueue navigation.
* Available doctor information.
* General platform questions.

### ⚠️ Medical Safety

ClinicQueue AI is an informational assistant.

It is **not a replacement for a qualified medical professional** and should not be used for emergency diagnosis or treatment.

---

# ♿ Accessibility Workflow

Accessibility is integrated into the user interface.

```mermaid
flowchart TD

    A[Accessibility Button] --> B[Accessibility Panel]

    B --> C[Color Inversion]
    B --> D[Large Text]
    B --> E[Read Page Aloud]
    B --> F[High Contrast]
    B --> G[Reset Accessibility]

    C --> H[Save Preference]
    D --> H
    E --> H
    F --> H

    H --> I[Local Storage]

    I --> J[Restore Preference]
```

### Accessibility Features

#### 🎨 Color Inversion

Inverts the interface colors to improve visual accessibility.

#### 🔠 Large Text

Increases text size to make information easier to read.

#### 🔊 Read Page Aloud

Uses browser speech functionality to read page content aloud.

#### 🎨 High Contrast

Improves contrast between text, backgrounds, borders, and interface elements.

#### 🔄 Reset

Allows users to restore the default interface.

#### 💾 Persistent Settings

Accessibility preferences are stored locally so the selected mode can be restored when the user returns to the application.

---

# 🏗️ System Architecture

ClinicQueue follows a Flask-based web architecture.

```mermaid
flowchart TD

    A[User Browser]

    A --> B[HTML / CSS / JavaScript]

    B --> C[Flask Application]

    C --> D[Authentication Routes]
    C --> E[Patient Routes]
    C --> F[Doctor Routes]
    C --> G[Appointment Routes]
    C --> H[Queue Routes]
    C --> I[AI Routes]

    D --> J[(MySQL Database)]
    E --> J
    F --> J
    G --> J
    H --> J

    I --> K[AI Service]
```

---

# 🛠️ Technology Stack

## Frontend

* HTML5
* CSS3
* JavaScript
* Responsive Web Design

## Backend

* Python
* Flask
* Flask Blueprints

## Database

* MySQL
* MySQL Connector/Python

## AI

* AI API integration
* JavaScript Fetch API
* Flask AI endpoint

## Development Environment

* PyCharm
* XAMPP
* MySQL
* Git
* GitHub

---

# 📁 Project Structure

```text
ClinicQueue/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── database/
│   └── db.py
│
├── routes/
│   ├── auth.py
│   ├── patient.py
│   ├── doctor.py
│   ├── appointment.py
│   ├── queue.py
│   └── ai.py
│
├── static/
│   ├── accessibility.css
│   ├── accessibility.js
│   ├── style.css
│   └── ...
│
└── templates/
    ├── welcome.html
    ├── login.html
    ├── register.html
    ├── patient/
    ├── doctor/
    └── ...
```

---

# 🗄️ Database Structure

ClinicQueue uses a relational MySQL database.

The main entities are:

```mermaid
erDiagram

    USERS ||--o| DOCTORS : "can be"
    USERS ||--o{ APPOINTMENTS : "books"
    CLINICS ||--o{ DOCTORS : employs
    CLINICS ||--o{ APPOINTMENTS : receives
    DOCTORS ||--o{ APPOINTMENTS : handles
    APPOINTMENTS ||--o| QUEUE : creates

    USERS {
        int id
        string full_name
        string email
        string phone
        string password_hash
        string role
        string language
    }

    CLINICS {
        int id
        string name
        string location
        string phone
    }

    DOCTORS {
        int id
        int user_id
        int clinic_id
        string specialization
        boolean available
    }

    APPOINTMENTS {
        int id
        int patient_id
        int doctor_id
        int clinic_id
        date appointment_date
        string status
    }

    QUEUE {
        int id
        int patient_id
        int clinic_id
        int appointment_id
        int queue_number
        string status
    }
```

---

# 🔐 Authentication & Authorization

ClinicQueue uses session-based authentication.

Different users receive access according to their role.

```mermaid
flowchart TD

    A[Login] --> B{Valid Credentials?}

    B -->|No| C[Return to Login]
    B -->|Yes| D{User Role}

    D -->|Patient| E[Patient Dashboard]
    D -->|Doctor| F[Doctor Dashboard]
    D -->|Admin| G[Admin Dashboard]
```

This prevents users from accessing functionality intended for another role.

---

# 🔒 Security

ClinicQueue follows basic application security practices, including:

* Password hashing.
* Session-based authentication.
* Role-based authorization.
* Protected routes.
* Environment variables for sensitive credentials.
* Server-side validation.
* Safe handling of AI responses.
* Protection of API keys and secrets.

Sensitive information such as API keys and secret keys should never be committed to GitHub.

---

# ⚙️ Installation

## 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/ClinicQueue.git
```

```bash
cd ClinicQueue
```

---

## 2. Create a Virtual Environment

On Windows:

```bash
python -m venv venv
```

Activate it:

```bash
venv\Scripts\activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🗄️ Database Setup

ClinicQueue uses MySQL.

If using XAMPP:

1. Start MySQL.
2. Open phpMyAdmin.
3. Create a database named:

```text
clinic
```

4. Configure the application's database connection.

---

# 🔐 Environment Configuration

Create a `.env` file in the project root.

Example:

```env
SECRET_KEY=your_secret_key

DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_NAME=clinic

AI_API_KEY=your_ai_api_key
```

Never upload real credentials to GitHub.

Add `.env` to `.gitignore`.

---

# ▶️ Running ClinicQueue

Start the Flask application:

```bash
python app.py
```

Then open:

```text
http://127.0.0.1:5000/
```

The ClinicQueue welcome page should load.

---

# 🧪 Testing

ClinicQueue should be tested through the complete system workflow.

### Patient

* Register.
* Login.
* Book appointment.
* Confirm appointment.
* Receive queue number.
* Monitor queue.
* Attend consultation.

### Doctor

* Login.
* View queue.
* Call next patient.
* Start consultation.
* Complete consultation.

### AI

* Open AI assistant.
* Send questions.
* Receive responses.
* Test quick actions.
* Reset conversation.

### Accessibility

* Open accessibility menu.
* Test color inversion.
* Test large text.
* Test read aloud.
* Test high contrast.
* Test reset.
* Refresh the page and verify saved preferences.

---

# 🌍 Accessibility & Inclusion

ClinicQueue is designed to support a wider range of users.

The accessibility system provides alternatives for users who may experience difficulty with:

* Reading small text.
* Distinguishing colors.
* Reading traditional web content.
* Navigating interfaces visually.

The AI assistant can additionally provide conversational guidance through the application.

---

# 🔮 Future Improvements

Potential future versions may include:

* English/French language switching.
* Cameroon Pidgin support.
* Voice navigation.
* SMS notifications.
* Email notifications.
* WhatsApp notifications.
* Multiple clinic management.
* Advanced clinic analytics.
* Doctor scheduling.
* Online payment.
* Clinic directions.
* Queue-time prediction.
* Progressive Web App support.
* Cloud deployment.
* Two-factor authentication.
* Electronic medical records.

The current version intentionally prioritizes the core appointment and queue-management workflow.

---

# 🎓 Project Significance

ClinicQueue demonstrates how software can be used to solve a practical healthcare problem.

The project combines:

* **Web development**
* **Database management**
* **Healthcare technology**
* **Artificial intelligence**
* **Accessibility**
* **User-centered design**
* **Authentication**
* **Real-time queue management**

Rather than building a system focused only on appearance, ClinicQueue focuses on providing a complete functional workflow from appointment booking to consultation.

---

# 🏆 Project Goal

The primary goal of ClinicQueue is simple:

> **Reduce unnecessary waiting and make clinic visits easier to understand.**

The platform gives patients more information about their appointments and queue while giving doctors a structured way to manage patient flow.

---

# 👨‍💻 Author

**Houseni Divano**

HealthTech / Software Development Project

🇨🇲 Cameroon

---

# 📄 License

This project was developed as an educational software project.

Copyright © 2026 ClinicQueue.

---

## ❤️ ClinicQueue

**Better healthcare. Less waiting.**

A smarter, more accessible way to manage clinic appointments and patient queues.
