from flask import Flask, render_template, request, redirect, session
import mysql.connector
import matplotlib.pyplot as plt

app = Flask(__name__)

app.secret_key = "healthcare_secret"

# Database Connection

import os
import mysql.connector

db = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD",
"Raje@7997"),
    database=os.getenv("DB_NAME", 
"healthcare_db"),
    port=int(os.getenv("DB_PORT", 3306))
)
cursor = db.cursor()


# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        query = "SELECT * FROM admin WHERE username=%s AND password=%s"

        values = (username, password)

        cursor.execute(query, values)

        admin = cursor.fetchone()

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

        cursor.execute(query, ('%' + search + '%',))

    else:

        cursor.execute("SELECT * FROM patients")

    patients = cursor.fetchall()


    # Total Patients
    cursor.execute("SELECT COUNT(*) FROM patients")
    total_patients = cursor.fetchone()[0]


    # Total Doctors
    cursor.execute("SELECT COUNT(*) FROM doctors")
    total_doctors = cursor.fetchone()[0]


    # Total Appointments
    cursor.execute("SELECT COUNT(*) FROM appointments")
    total_appointments = cursor.fetchone()[0]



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

    cursor.execute("SELECT * FROM doctors")

    doctors = cursor.fetchall()

    return render_template("doctors.html", doctors=doctors)

# Appointments Page
@app.route('/appointments')
def appointments():

    cursor.execute("SELECT * FROM appointments")

    appointments = cursor.fetchall()

    return render_template("appointments.html", appointments=appointments)
@app.route('/add_appointment', methods=['GET', 'POST'])
def add_appointment():

    if request.method == 'POST':

        patient_id = request.form['patient_id']
        doctor_id = request.form['doctor_id']
        appointment_date = request.form['appointment_date']
        status = request.form['status']

        cursor = db.cursor()   # ✅ IMPORTANT FIX

        query = """
        INSERT INTO appointments
        (patient_id, doctor_id, appointment_date, status)
        VALUES (%s, %s, %s, %s)
        """

        values = (patient_id, doctor_id, appointment_date, status)

        cursor.execute(query, values)

        db.commit()

        return redirect('/appointments')

    return render_template("add_appointment.html")
# Delete Appointment
@app.route('/delete_appointment/<int:id>')
def delete_appointment(id):

    query = "DELETE FROM appointments WHERE appointment_id = %s"

    cursor.execute(query, (id,))

    db.commit()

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

        cursor.execute(query, values)

        db.commit()

        return redirect('/')

    return render_template("register.html")


# Delete Patient
@app.route('/delete/<int:id>')
def delete(id):

    query = "DELETE FROM patients WHERE patient_id = %s"

    cursor.execute(query, (id,))

    db.commit()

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

        cursor.execute(query, values)

        db.commit()

        return redirect('/')

    query = "SELECT * FROM patients WHERE patient_id = %s"

    cursor.execute(query, (id,))

    patient = cursor.fetchone()

    return render_template("edit.html", patient=patient)


# Run App
if __name__ == '__main__':

    app.run(debug=True)