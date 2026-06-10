import os
from urllib.parse import urlparse

from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "healthcare_secret")


def get_db_config():
    database_url = os.environ.get("DATABASE_URL")

    if database_url:
        parsed = urlparse(database_url)
        return {
            "host": parsed.hostname,
            "port": parsed.port or 3306,
            "user": parsed.username,
            "password": parsed.password,
            "database": parsed.path.lstrip("/"),
        }

    return {
        "host": os.environ.get("DB_HOST", "localhost"),
        "port": int(os.environ.get("DB_PORT", 3306)),
        "user": os.environ.get("DB_USER", "root"),
        "password": os.environ.get("DB_PASSWORD", ""),
        "database": os.environ.get("DB_NAME", "healthcare_db"),
    }


def get_db_connection():
    return mysql.connector.connect(**get_db_config())


def fetch_one(query, values=None):
    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute(query, values or ())
        return cursor.fetchone()
    finally:
        cursor.close()
        db.close()


def fetch_all(query, values=None):
    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute(query, values or ())
        return cursor.fetchall()
    finally:
        cursor.close()
        db.close()


def execute_write(query, values=None):
    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute(query, values or ())
        db.commit()
    finally:
        cursor.close()
        db.close()


# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        query = "SELECT * FROM admin WHERE username=%s AND password=%s"
        values = (username, password)
        admin = fetch_one(query, values)

        if admin:
            session['admin'] = username
            return redirect('/')

    return render_template("login.html")


# Logout
@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect('/login')


# Home Page
@app.route('/')
def home():
    if 'admin' not in session:
        return redirect('/login')

    search = request.args.get('search')

    if search:
        query = "SELECT * FROM patients WHERE name LIKE %s"
        patients = fetch_all(query, ('%' + search + '%',))
    else:
        patients = fetch_all("SELECT * FROM patients")

    total_patients = fetch_one("SELECT COUNT(*) FROM patients")[0]
    total_doctors = fetch_one("SELECT COUNT(*) FROM doctors")[0]
    total_appointments = fetch_one("SELECT COUNT(*) FROM appointments")[0]

    return render_template(
        "index.html",
        patients=patients,
        total_patients=total_patients,
        total_doctors=total_doctors,
        total_appointments=total_appointments
    )


# Doctors Page
@app.route('/doctors')
def doctors():
    doctors = fetch_all("SELECT * FROM doctors")
    return render_template("doctors.html", doctors=doctors)


# Appointments Page
@app.route('/appointments')
def appointments():
    appointments = fetch_all("SELECT * FROM appointments")
    return render_template("appointments.html", appointments=appointments)


@app.route('/add_appointment', methods=['GET', 'POST'])
def add_appointment():
    if request.method == 'POST':
        patient_id = request.form['patient_id']
        doctor_id = request.form['doctor_id']
        appointment_date = request.form['appointment_date']
        status = request.form['status']

        query = """
        INSERT INTO appointments
        (patient_id, doctor_id, appointment_date, status)
        VALUES (%s, %s, %s, %s)
        """
        values = (patient_id, doctor_id, appointment_date, status)
        execute_write(query, values)

        return redirect('/appointments')

    return render_template("add_appointment.html")


# Delete Appointment
@app.route('/delete_appointment/<int:id>')
def delete_appointment(id):
    query = "DELETE FROM appointments WHERE appointment_id = %s"
    execute_write(query, (id,))
    return redirect('/appointments')


# Register Page
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        phone = request.form['phone']

        query = """
        INSERT INTO patients (name, age, gender, phone)
        VALUES (%s, %s, %s, %s)
        """
        values = (name, age, gender, phone)
        execute_write(query, values)

        return redirect('/')

    return render_template("register.html")


# Delete Patient
@app.route('/delete/<int:id>')
def delete(id):
    query = "DELETE FROM patients WHERE patient_id = %s"
    execute_write(query, (id,))
    return redirect('/')


# Edit Patient
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        phone = request.form['phone']

        query = """
        UPDATE patients
        SET name=%s, age=%s, gender=%s, phone=%s
        WHERE patient_id=%s
        """
        values = (name, age, gender, phone, id)
        execute_write(query, values)

        return redirect('/')

    query = "SELECT * FROM patients WHERE patient_id = %s"
    patient = fetch_one(query, (id,))

    return render_template("edit.html", patient=patient)


# Run App
if __name__ == '__main__':
    app.run(debug=True)
