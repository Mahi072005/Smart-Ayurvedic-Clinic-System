from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash, send_from_directory
import mysql.connector
from werkzeug.utils import secure_filename
import os
import webbrowser
import threading
import time
import re
from datetime import datetime, timedelta

# ================= FLASK CONFIG =================

app = Flask(
    __name__,
    template_folder="medclinic_portal/templates",
    static_folder="medclinic_portal/static"
)

app.secret_key = "supersecretkey"

UPLOAD_FOLDER = "medclinic_portal/static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# ================= SERVE UPLOADED FILES =================

@app.route('/static/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

# ================= DATABASE CONNECTION =================

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="hospital_db"
    )

# ================= HELPER =================

def allowed_image(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

# ================= HOME =================

@app.route("/")
def home():
    return render_template("index1.html")

# ================= BASIC WEBSITE PAGES =================

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/service")
def service():
    return render_template("service.html")

@app.route("/product")
def product():
    return render_template("product.html")

@app.route("/checkout")
def checkout():
    return render_template("checkout.html")

@app.route("/track-order")
def track_order():
    return render_template("track-order.html")

@app.route("/login-page")
def login_page():
    return render_template("login.html")

# ================= BOOK APPOINTMENT =================

@app.route("/book-appointment", methods=["GET", "POST"])
def book_appointment():

    if request.method == "POST":

        first_name = request.form.get("firstName",  "").strip()
        last_name  = request.form.get("lastName",   "").strip()
        phone      = request.form.get("phone",      "").strip()
        email      = request.form.get("email",      "").strip()
        age        = request.form.get("age",        "").strip()
        gender     = request.form.get("gender",     "").strip()
        city       = request.form.get("city",       "").strip()
        treatment  = request.form.get("treatment",  "").strip()
        mode       = request.form.get("mode",       "In-Person").strip()
        concern    = request.form.get("concern",    "").strip()
        appt_date  = request.form.get("apptDate",   "").strip()
        appt_time  = request.form.get("apptTime",   "").strip()
        source     = request.form.get("source",     "").strip()

        patient_name = (first_name + " " + last_name).strip()

        # ── Required fields ───────────────────────────────────
        if not all([first_name, last_name, phone, age, gender, treatment, appt_date, appt_time]):
            return jsonify({"success": False, "message": "Please fill in all required fields."}), 400

        # ── Parse time for MySQL ──────────────────────────────
        try:
            time_obj   = datetime.strptime(appt_time.strip(), "%I:%M %p")
            mysql_time = time_obj.strftime("%H:%M:%S")
        except ValueError:
            mysql_time = appt_time

        doctor_name = "Dr. Ela Rasal"

        try:
            conn   = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO appointments
                    (patient_id, patient_name, doctor_name, department,
                     appointment_date, appointment_time,
                     room, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                0,
                patient_name,
                doctor_name,
                treatment,
                appt_date,
                mysql_time,
                None,
                "pending"
            ))

            booking_id = cursor.lastrowid
            conn.commit()
            cursor.close()
            conn.close()

            ref = "AYU{}{:04d}".format(datetime.now().year, booking_id)

            return jsonify({
                "success"    : True,
                "booking_ref": ref,
                "message"    : "Appointment booked successfully!"
            })

        except Exception as e:
            print("Appointment DB Error:", e)
            return jsonify({
                "success": False,
                "message": "Something went wrong. Please try again or call us directly."
            }), 500

    return render_template("book_appointment.html")


@app.route("/booking-confirmation")
def booking_confirmation():
    booking_id   = session.pop("booking_id",   "AYU2025XXXX")
    patient_name = session.pop("patient_name", "Patient")
    return render_template(
        "booking_confirmation.html",
        booking_id   = booking_id,
        patient_name = patient_name
    )

# ================= TREATMENT PAGES =================

@app.route("/thyroid")
def thyroid():
    return render_template("thyroid.html")

@app.route("/kidney")
def kidney():
    return render_template("kidney.html")

@app.route("/skin")
def skin():
    return render_template("skin.html")

@app.route("/diesisi")
def diesisi():
    return render_template("diesisi.html")

@app.route("/piles")
def piles():
    return render_template("piles.html")

@app.route("/impotency")
def impotency():
    return render_template("impotency.html")

@app.route("/weight")
def weight():
    return render_template("weight.html")

@app.route("/liver")
def liver():
    return render_template("liver.html")

@app.route("/diabetes")
def diabetes():
    return render_template("diabetes.html")

@app.route("/pcod")
def pcod():
    return render_template("pcod.html")

@app.route("/asthama")
def asthama():
    return render_template("asthama.html")

@app.route("/arthritis")
def arthritis():
    return render_template("arthritis.html")

@app.route("/cancer")
def cancer():
    return render_template("cancer.html")

@app.route("/corn")
def corn():
    return render_template("corn.html")

# ================= REGISTER =================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return render_template("register.html")

    data = request.get_json()

    name          = data.get("name")
    email         = data.get("email")
    password      = data.get("password")
    phone         = data.get("phone", "")
    date_of_birth = data.get("date_of_birth", "")
    gender        = data.get("gender", "")
    address       = data.get("address", "")

    try:
        conn   = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO patients
            (name, email, password, phone, date_of_birth, gender, address, joined_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
        """, (name, email, password, phone, date_of_birth, gender, address))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"success": True, "message": "Registration successful!"})

    except Exception as e:
        return jsonify({"success": False, "error": str(e), "message": "Registration failed. Email may already exist."})

# ================= LOGIN =================

@app.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    email    = data.get("email")
    password = data.get("password")
    role     = data.get("role")

    if role == "doctor":
        if email == "doctor@gmail.com" and password == "Doctor@123":
            session.clear()
            session["doctor"] = True
            return jsonify({"success": True, "role": "doctor"})
        return jsonify({"success": False, "message": "Invalid doctor credentials."})

    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM patients WHERE email=%s AND password=%s",
            (email, password)
        )

        patient = cursor.fetchone()
        cursor.close()
        conn.close()

        if patient:
            session.clear()
            session["patient_id"] = patient["id"]
            return jsonify({"success": True, "role": "patient"})
        else:
            return jsonify({"success": False, "message": "Invalid email or password."})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

# ================= DOCTOR DASHBOARD =================

@app.route("/doctor_dashboard")
def doctor_dashboard():

    if "doctor" not in session:
        return redirect(url_for("home"))

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM patients")
    patients = cursor.fetchall()

    today = datetime.today().strftime("%Y-%m-%d")
    try:
        cursor.execute("""
            SELECT a.*, p.name as patient_name_resolved
            FROM appointments a
            LEFT JOIN patients p ON p.id = a.patient_id
            WHERE a.appointment_date = %s
            ORDER BY a.appointment_time ASC
        """, (today,))
        todays_appointments = cursor.fetchall()

        for appt in todays_appointments:
            if appt.get("appointment_time"):
                try:
                    t = appt["appointment_time"]
                    if isinstance(t, timedelta):
                        total_seconds = int(t.total_seconds())
                        h = total_seconds // 3600
                        m = (total_seconds % 3600) // 60
                        period = "AM" if h < 12 else "PM"
                        h12 = h % 12 or 12
                        appt["time_formatted"] = f"{h12}:{m:02d} {period}"
                    else:
                        appt["time_formatted"] = str(t)
                except Exception:
                    appt["time_formatted"] = str(appt["appointment_time"])
            else:
                appt["time_formatted"] = "—"
    except Exception:
        todays_appointments = []

    try:
        cursor.execute("""
            SELECT COUNT(DISTINCT patient_id) as cnt
            FROM tasks WHERE status = 'Pending'
        """)
        row = cursor.fetchone()
        active_treatments = row["cnt"] if row else 0
    except Exception:
        active_treatments = 0

    cursor.close()
    conn.close()

    doctor_photo = None
    for ext in ["jpg", "jpeg", "png", "webp", "gif"]:
        candidate = f"doctor_profile.{ext}"
        if os.path.exists(os.path.join(UPLOAD_FOLDER, candidate)):
            doctor_photo = candidate
            break

    return render_template(
        "doctor_dashboard.html",
        doctor_name         = "Dr Ela Rasal",
        total_patients      = len(patients),
        patients            = patients,
        doctor_photo        = doctor_photo,
        todays_appointments = todays_appointments,
        appt_count          = len(todays_appointments),
        active_treatments   = active_treatments,
    )

# ================= ANALYTICS PAGE =================

@app.route("/analytics")
def analytics():

    if "doctor" not in session:
        return redirect(url_for("home"))

    return render_template(
        "analytics.html",
        doctor_name = "Dr Ela Rasal",
    )

# ================= API: ANALYTICS (REAL-TIME) =================

@app.route("/api/analytics")
def api_analytics():

    if "doctor" not in session:
        return jsonify({"success": False, "message": "Unauthorized"}), 401

    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        today  = datetime.today().strftime("%Y-%m-%d")

        cursor.execute("SELECT COUNT(*) AS cnt FROM patients")
        total_patients = cursor.fetchone()["cnt"]

        cursor.execute(
            "SELECT COUNT(*) AS cnt FROM appointments WHERE appointment_date = %s",
            (today,)
        )
        appt_count = cursor.fetchone()["cnt"]

        try:
            cursor.execute(
                "SELECT COUNT(DISTINCT patient_id) AS cnt FROM tasks WHERE status = 'Pending'"
            )
            active_treatments = cursor.fetchone()["cnt"]
        except Exception:
            active_treatments = 0

        cursor.execute("SELECT COALESCE(SUM(grand_total), 0) AS total, COUNT(*) AS cnt FROM orders")
        rev_row    = cursor.fetchone()
        grand_total  = float(rev_row["total"])
        order_count  = rev_row["cnt"]

        cursor.execute("""
            SELECT
                COALESCE(NULLIF(TRIM(payment_method), ''), 'Unknown') AS method,
                COUNT(*)                                               AS cnt,
                COALESCE(SUM(grand_total), 0)                         AS total
            FROM orders
            GROUP BY method
            ORDER BY cnt DESC
            LIMIT 6
        """)
        payment_methods = [
            {"method": r["method"], "count": r["cnt"], "total": float(r["total"])}
            for r in cursor.fetchall()
        ]

        cursor.execute("""
            SELECT
                COALESCE(NULLIF(TRIM(department), ''), 'General') AS dept,
                COUNT(*) AS cnt
            FROM appointments
            GROUP BY dept
            ORDER BY cnt DESC
            LIMIT 8
        """)
        dept_rows   = cursor.fetchall()
        treat_labels = [r["dept"] for r in dept_rows]
        treat_values = [r["cnt"]  for r in dept_rows]

        cursor.execute("""
            SELECT
                COALESCE(NULLIF(TRIM(status), ''), 'Pending') AS status,
                COUNT(*) AS cnt
            FROM appointments
            GROUP BY status
            ORDER BY cnt DESC
        """)
        status_rows   = cursor.fetchall()
        status_labels = [r["status"].capitalize() for r in status_rows]
        status_values = [r["cnt"] for r in status_rows]

        monthly_labels       = []
        monthly_revenue      = []
        monthly_appointments = []

        now = datetime.today()
        for i in range(5, -1, -1):
            mo = (now.month - i - 1) % 12 + 1
            yr = now.year + ((now.month - i - 1) // 12)
            monthly_labels.append(datetime(yr, mo, 1).strftime("%b %y"))

            cursor.execute("""
                SELECT COALESCE(SUM(grand_total), 0) AS rev
                FROM orders
                WHERE YEAR(created_at) = %s AND MONTH(created_at) = %s
            """, (yr, mo))
            monthly_revenue.append(float(cursor.fetchone()["rev"]))

            cursor.execute("""
                SELECT COUNT(*) AS cnt
                FROM appointments
                WHERE YEAR(appointment_date) = %s AND MONTH(appointment_date) = %s
            """, (yr, mo))
            monthly_appointments.append(cursor.fetchone()["cnt"])

        cursor.execute("""
            SELECT
                COALESCE(NULLIF(TRIM(city), ''), 'Unknown') AS city,
                COUNT(*) AS cnt
            FROM orders
            GROUP BY city
            ORDER BY cnt DESC
            LIMIT 8
        """)
        city_rows   = cursor.fetchall()
        city_labels = [r["city"] for r in city_rows]
        city_values = [r["cnt"]  for r in city_rows]

        cursor.execute("""
            SELECT
                COALESCE(NULLIF(TRIM(treatment), ''), 'General') AS treatment,
                COUNT(*) AS cnt
            FROM reports
            WHERE treatment IS NOT NULL AND TRIM(treatment) != ''
            GROUP BY treatment
            ORDER BY cnt DESC
            LIMIT 7
        """)
        diag_rows   = cursor.fetchall()
        diag_labels = [r["treatment"] for r in diag_rows]
        diag_values = [r["cnt"]       for r in diag_rows]

        if not diag_labels:
            diag_labels = treat_labels[:7]
            diag_values = treat_values[:7]

        growth_labels = []
        growth_values = []

        for i in range(5, -1, -1):
            mo = (now.month - i - 1) % 12 + 1
            yr = now.year + ((now.month - i - 1) // 12)
            growth_labels.append(datetime(yr, mo, 1).strftime("%b %y"))

            cursor.execute("""
                SELECT COUNT(*) AS cnt
                FROM patients
                WHERE YEAR(joined_date) = %s AND MONTH(joined_date) = %s
            """, (yr, mo))
            growth_values.append(cursor.fetchone()["cnt"])

        cursor.execute("""
            SELECT
                a.id,
                a.patient_name,
                a.doctor_name,
                a.department,
                a.appointment_date,
                a.appointment_time,
                a.status
            FROM appointments a
            ORDER BY a.appointment_date DESC, a.appointment_time DESC
            LIMIT 10
        """)
        recent_rows = cursor.fetchall()

        cursor.close()
        conn.close()

        recent_appointments = []
        for r in recent_rows:
            time_fmt = "—"
            if r.get("appointment_time"):
                try:
                    t = r["appointment_time"]
                    if isinstance(t, timedelta):
                        total_seconds = int(t.total_seconds())
                        h = total_seconds // 3600
                        m = (total_seconds % 3600) // 60
                        period = "AM" if h < 12 else "PM"
                        h12 = h % 12 or 12
                        time_fmt = f"{h12}:{m:02d} {period}"
                    else:
                        time_fmt = str(t)
                except Exception:
                    time_fmt = str(r["appointment_time"])

            appt_date_str = "—"
            if r.get("appointment_date"):
                try:
                    appt_date_str = r["appointment_date"].strftime("%d %b %Y")
                except Exception:
                    appt_date_str = str(r["appointment_date"])

            recent_appointments.append({
                "id":               r["id"],
                "patient_name":     r["patient_name"] or "—",
                "doctor_name":      r["doctor_name"]  or "—",
                "department":       r["department"]   or "—",
                "appointment_date": appt_date_str,
                "time_formatted":   time_fmt,
                "status":           (r["status"] or "pending").capitalize(),
            })

        return jsonify({
            "success": True,

            "stats": {
                "total_patients":    total_patients,
                "appt_count":        appt_count,
                "active_treatments": active_treatments,
            },

            "revenue": {
                "grand_total":     grand_total,
                "order_count":     order_count,
                "payment_methods": payment_methods,
            },

            "treatments": {
                "labels": treat_labels,
                "values": treat_values,
            },

            "appt_status": {
                "labels": status_labels,
                "values": status_values,
            },

            "monthly_trend": {
                "labels":       monthly_labels,
                "revenue":      monthly_revenue,
                "appointments": monthly_appointments,
            },

            "cities": {
                "labels": city_labels,
                "values": city_values,
            },

            "diagnoses": {
                "labels": diag_labels,
                "values": diag_values,
            },

            "patient_growth": {
                "labels": growth_labels,
                "values": growth_values,
            },

            "recent_appointments": recent_appointments,
        })

    except Exception as e:
        print("Analytics API error:", e)
        return jsonify({"success": False, "message": str(e)}), 500

# ================= UPLOAD DOCTOR PHOTO =================

@app.route("/upload_doctor_photo", methods=["POST"])
def upload_doctor_photo():

    if "doctor" not in session:
        return jsonify({"success": False, "message": "Unauthorized."}), 401

    file = request.files.get("photo")

    if not file or file.filename == "":
        return jsonify({"success": False, "message": "No file selected."}), 400

    if not allowed_image(file.filename):
        return jsonify({"success": False, "message": "Only image files (jpg, png, gif, webp) are allowed."}), 400

    for ext in ["jpg", "jpeg", "png", "webp", "gif"]:
        old = os.path.join(UPLOAD_FOLDER, f"doctor_profile.{ext}")
        if os.path.exists(old):
            os.remove(old)

    ext       = file.filename.rsplit('.', 1)[1].lower()
    file_name = f"doctor_profile.{ext}"
    file.save(os.path.join(UPLOAD_FOLDER, file_name))

    photo_url = url_for('uploaded_file', filename=file_name)
    return jsonify({"success": True, "photo_url": photo_url, "message": "Doctor photo updated!"})

# ================= UPLOAD REPORT =================

@app.route("/upload_report/<int:patient_id>", methods=["GET", "POST"])
def upload_report(patient_id):

    if "doctor" not in session:
        return redirect(url_for("home"))

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM patients WHERE id=%s", (patient_id,))
    patient = cursor.fetchone()

    if request.method == "POST":

        report_title = request.form.get("report_title")
        diagnosis    = request.form.get("diagnosis")
        symptoms     = request.form.get("symptoms")
        treatment    = request.form.get("treatment")
        notes        = request.form.get("notes", "")

        file      = request.files.get("file")
        file_name = None

        if file and file.filename != "":
            file_name = secure_filename(file.filename)
            file.save(os.path.join(UPLOAD_FOLDER, file_name))

        cursor.execute("""
            INSERT INTO reports
            (patient_id, patient_name, report_title, diagnosis, symptoms, treatment, notes, file_name, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
        """, (
            patient_id, patient["name"],
            report_title, diagnosis, symptoms, treatment, notes, file_name
        ))

        conn.commit()
        cursor.close()
        conn.close()

        flash("Report uploaded successfully!", "success")
        return redirect(url_for("doctor_dashboard"))

    cursor.close()
    conn.close()

    return render_template("upload_report.html", patient=patient)

# ================= UPLOAD PROFILE PHOTO =================

@app.route("/upload_profile_photo", methods=["POST"])
def upload_profile_photo():

    if "patient_id" not in session:
        return jsonify({"success": False, "message": "Not logged in."}), 401

    patient_id = session["patient_id"]

    file = request.files.get("photo")

    if not file or file.filename == "":
        return jsonify({"success": False, "message": "No file selected."}), 400

    if not allowed_image(file.filename):
        return jsonify({"success": False, "message": "Only image files (jpg, png, gif, webp) are allowed."}), 400

    ext       = file.filename.rsplit('.', 1)[1].lower()
    file_name = f"profile_{patient_id}.{ext}"
    save_path = os.path.join(UPLOAD_FOLDER, file_name)
    file.save(save_path)

    try:
        conn   = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*) FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME   = 'patients'
              AND COLUMN_NAME  = 'profile_photo'
        """)
        col_exists = cursor.fetchone()[0]

        if not col_exists:
            cursor.execute("""
                ALTER TABLE patients
                ADD COLUMN profile_photo VARCHAR(255) DEFAULT NULL
            """)

        cursor.execute("""
            UPDATE patients SET profile_photo = %s WHERE id = %s
        """, (file_name, patient_id))

        conn.commit()
        cursor.close()
        conn.close()

        photo_url = url_for('uploaded_file', filename=file_name)
        return jsonify({"success": True, "photo_url": photo_url, "message": "Profile photo updated!"})

    except Exception as e:
        print("Profile photo DB error:", e)
        return jsonify({"success": False, "message": "Database error: " + str(e)}), 500

# ================= PATIENT DASHBOARD =================

@app.route("/dashboard")
def dashboard():

    if "patient_id" not in session:
        return redirect(url_for("home"))

    patient_id = session["patient_id"]

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM reports
        WHERE patient_id = %s
        ORDER BY id DESC
    """, (patient_id,))
    reports = cursor.fetchall()

    today = datetime.today().strftime("%Y-%m-%d")
    try:
        cursor.execute("""
            SELECT * FROM tasks
            WHERE patient_id = %s AND date = %s
            ORDER BY time ASC
        """, (patient_id, today))
        tasks = cursor.fetchall()

        for task in tasks:
            if task.get("time"):
                try:
                    t = task["time"]
                    if isinstance(t, timedelta):
                        total_seconds = int(t.total_seconds())
                        hours   = total_seconds // 3600
                        minutes = (total_seconds % 3600) // 60
                        period  = "AM" if hours < 12 else "PM"
                        h12     = hours % 12 or 12
                        task["time_formatted"] = f"{h12}:{minutes:02d} {period}"
                    else:
                        task["time_formatted"] = str(t)
                except Exception:
                    task["time_formatted"] = str(task["time"])
    except Exception:
        tasks = []

    try:
        streak = 0
        check_date = datetime.today().date()
        while True:
            date_str = check_date.strftime("%Y-%m-%d")
            cursor.execute("""
                SELECT COUNT(*) as total,
                       SUM(status='Completed') as done
                FROM tasks
                WHERE patient_id = %s AND date = %s
            """, (patient_id, date_str))
            row = cursor.fetchone()
            if row and row["total"] and row["total"] > 0 and row["done"] == row["total"]:
                streak += 1
                check_date -= timedelta(days=1)
            else:
                break
    except Exception:
        streak = 0

    try:
        cursor.execute("""
            SELECT treatment FROM reports
            WHERE patient_id = %s
            ORDER BY id DESC LIMIT 1
        """, (patient_id,))
        tr = cursor.fetchone()
        treatment = tr["treatment"] if tr else None
    except Exception:
        treatment = None

    try:
        cursor.execute("SELECT * FROM patients WHERE id = %s", (patient_id,))
        patient = cursor.fetchone()
    except Exception:
        patient = None

    cursor.close()
    conn.close()

    return render_template(
        "dashboard.html",
        reports   = reports,
        tasks     = tasks,
        streak    = streak,
        treatment = treatment,
        patient   = patient
    )

# ================= COMPLETE TASK =================

@app.route("/complete_task/<int:task_id>")
def complete_task(task_id):

    if "patient_id" not in session:
        return redirect(url_for("home"))

    conn   = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE tasks SET status='Completed' WHERE id=%s",
        (task_id,)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("dashboard"))

# ================= VIEW REPORT =================

@app.route("/view_report/<int:report_id>")
def view_report(report_id):

    if "patient_id" not in session and "doctor" not in session:
        return redirect(url_for("home"))

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM reports WHERE id = %s", (report_id,))
    report = cursor.fetchone()

    cursor.close()
    conn.close()

    if not report:
        flash("Report not found.", "error")
        return redirect(url_for("dashboard"))

    return render_template("view_report.html", report=report)

# ================= MEDICAL RECORDS =================

@app.route("/medical_records")
def medical_records():

    if "patient_id" not in session:
        return redirect(url_for("home"))

    patient_id = session["patient_id"]

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM reports
        WHERE patient_id = %s
        ORDER BY id DESC
    """, (patient_id,))
    reports = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("medical_records.html", reports=reports)

# ================= PERSONAL DETAILS =================

@app.route("/personal_details")
def personal_details():

    if "patient_id" not in session:
        return redirect(url_for("home"))

    patient_id = session["patient_id"]

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM patients WHERE id = %s", (patient_id,))
    patient = cursor.fetchone()

    try:
        cursor.execute("""
            SELECT * FROM tasks
            WHERE patient_id = %s
            ORDER BY date DESC, time ASC
        """, (patient_id,))
        treatments = cursor.fetchall()
    except Exception:
        treatments = []

    cursor.close()
    conn.close()

    return render_template(
        "personal_details.html",
        patient    = patient,
        treatments = treatments
    )

# ================= SETTINGS =================

@app.route("/settings", methods=["GET"])
def settings():

    if "patient_id" not in session:
        return redirect(url_for("home"))

    patient_id = session["patient_id"]

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM patients WHERE id = %s", (patient_id,))
    patient = cursor.fetchone()

    try:
        cursor.execute(
            "SELECT * FROM patient_settings WHERE patient_id = %s",
            (patient_id,)
        )
        settings_row = cursor.fetchone()
    except Exception:
        settings_row = None

    cursor.close()
    conn.close()

    return render_template(
        "settings.html",
        patient  = patient,
        settings = settings_row
    )

# ================= UPDATE PROFILE =================

@app.route("/update_profile", methods=["POST"])
def update_profile():

    if "patient_id" not in session:
        return redirect(url_for("home"))

    patient_id = session["patient_id"]
    first_name = request.form.get("first_name", "").strip()
    last_name  = request.form.get("last_name",  "").strip()
    email      = request.form.get("email",      "").strip()
    phone      = request.form.get("phone",      "").strip()
    full_name  = (first_name + " " + last_name).strip()

    conn   = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE patients
        SET name = %s, email = %s, phone = %s
        WHERE id = %s
    """, (full_name, email, phone, patient_id))

    conn.commit()
    cursor.close()
    conn.close()

    flash("Profile updated successfully!", "success")
    return redirect(url_for("settings"))

# ================= UPDATE DISPLAY SETTINGS =================

@app.route("/update_display", methods=["POST"])
def update_display():

    if "patient_id" not in session:
        return redirect(url_for("home"))

    patient_id  = session["patient_id"]
    theme       = request.form.get("theme",       "Light")
    language    = request.form.get("language",    "English")
    timezone    = request.form.get("timezone",    "IST")
    date_format = request.form.get("date_format", "DD/MM/YYYY")

    conn   = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patient_settings (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            patient_id  INT UNIQUE,
            theme       VARCHAR(20)  DEFAULT 'Light',
            language    VARCHAR(30)  DEFAULT 'English',
            timezone    VARCHAR(20)  DEFAULT 'IST',
            date_format VARCHAR(20)  DEFAULT 'DD/MM/YYYY'
        )
    """)

    cursor.execute("""
        INSERT INTO patient_settings (patient_id, theme, language, timezone, date_format)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            theme       = VALUES(theme),
            language    = VALUES(language),
            timezone    = VALUES(timezone),
            date_format = VALUES(date_format)
    """, (patient_id, theme, language, timezone, date_format))

    conn.commit()
    cursor.close()
    conn.close()

    flash("Display preferences saved!", "success")
    return redirect(url_for("settings"))

# ================= CALENDAR (PATIENT) =================

@app.route("/calendar")
def calendar():

    if "patient_id" not in session:
        return redirect(url_for("home"))

    return render_template("calendar.html")

# ================= CALENDAR API =================

@app.route("/api/tasks")
def api_tasks():

    if "patient_id" not in session:
        return jsonify([])

    patient_id = session["patient_id"]

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT id, task_description, date, time, status
            FROM tasks
            WHERE patient_id = %s
        """, (patient_id,))
        tasks = cursor.fetchall()
    except Exception:
        tasks = []

    cursor.close()
    conn.close()

    events = []
    for t in tasks:
        date_str = str(t["date"]) if t["date"] else ""
        time_str = ""
        if t.get("time"):
            try:
                tv = t["time"]
                if isinstance(tv, timedelta):
                    total_seconds = int(tv.total_seconds())
                    h = total_seconds // 3600
                    m = (total_seconds % 3600) // 60
                    time_str = f"T{h:02d}:{m:02d}:00"
                else:
                    time_str = "T" + str(tv)
            except Exception:
                time_str = ""

        events.append({
            "id":    t["id"],
            "title": t["task_description"],
            "start": date_str + time_str,
            "color": "#40916c" if t["status"] == "Completed" else "#1a3a2a"
        })

    return jsonify(events)

# ================= API — COMPLETE TASK =================

@app.route("/api/complete_task/<int:task_id>")
def api_complete_task(task_id):

    if "patient_id" not in session:
        return jsonify({"success": False})

    conn   = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE tasks SET status='Completed' WHERE id=%s",
        (task_id,)
    )

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"success": True})

# ================= DOCTOR CALENDAR =================

@app.route("/doctor_calendar")
def doctor_calendar():

    if "doctor" not in session:
        return redirect(url_for("home"))

    return render_template("doctor_calendar.html")

# ================= ASSIGN TASKS =================

@app.route("/assign_tasks", methods=["GET"])
def assign_tasks():

    if "doctor" not in session:
        return redirect(url_for("home"))

    date_selected = request.args.get("date", datetime.today().strftime("%Y-%m-%d"))

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM patients")
    patients = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "assign_tasks.html",
        date_selected = date_selected,
        patients      = patients
    )

# ================= API — ASSIGN TASK =================

@app.route("/api/assign_task", methods=["POST"])
def api_assign_task():

    if "doctor" not in session:
        return jsonify({"success": False, "error": "Unauthorized"})

    data        = request.get_json()
    patient_id  = data.get("patient_id")
    date        = data.get("date")
    time        = data.get("time")
    description = data.get("description")

    if not all([patient_id, date, description]):
        return jsonify({"success": False, "error": "Missing fields"})

    try:
        conn   = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id               INT AUTO_INCREMENT PRIMARY KEY,
                patient_id       INT,
                task_description TEXT,
                date             DATE,
                time             TIME,
                status           VARCHAR(30) DEFAULT 'Pending',
                created_at       DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            INSERT INTO tasks (patient_id, task_description, date, time, status)
            VALUES (%s, %s, %s, %s, 'Pending')
        """, (patient_id, description, date, time))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"success": True})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

# ================= PATIENT PROGRESS =================

@app.route("/patient_progress/<int:patient_id>")
def patient_progress(patient_id):

    if "doctor" not in session:
        return redirect(url_for("home"))

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM patients WHERE id = %s", (patient_id,))
    patient = cursor.fetchone()

    try:
        cursor.execute("""
            SELECT * FROM tasks
            WHERE patient_id = %s
            ORDER BY date ASC, time ASC
        """, (patient_id,))
        tasks = cursor.fetchall()
    except Exception:
        tasks = []

    for task in tasks:
        if task.get("time"):
            try:
                t = task["time"]
                if isinstance(t, timedelta):
                    total_seconds = int(t.total_seconds())
                    h = total_seconds // 3600
                    m = (total_seconds % 3600) // 60
                    period = "AM" if h < 12 else "PM"
                    h12 = h % 12 or 12
                    task["time"] = f"{h12}:{m:02d} {period}"
            except Exception:
                pass

    cursor.close()
    conn.close()

    total     = len(tasks)
    completed = sum(1 for t in tasks if t.get("status") == "Completed")
    pending   = total - completed
    percent   = round(completed / total * 100) if total > 0 else 0

    return render_template(
        "patient_progress.html",
        patient   = patient,
        tasks     = tasks,
        total     = total,
        completed = completed,
        pending   = pending,
        percent   = percent
    )

# ================= DELETE PATIENT =================

@app.route("/delete_patient/<int:patient_id>")
def delete_patient(patient_id):

    if "doctor" not in session:
        return redirect(url_for("home"))

    conn   = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("DELETE FROM tasks   WHERE patient_id = %s", (patient_id,))
        cursor.execute("DELETE FROM reports WHERE patient_id = %s", (patient_id,))
    except Exception:
        pass

    cursor.execute("DELETE FROM patients WHERE id = %s", (patient_id,))

    conn.commit()
    cursor.close()
    conn.close()

    flash("Patient removed successfully.", "success")
    return redirect(url_for("doctor_dashboard"))

# ================= DIET PLANNER =================

@app.route("/diet")
def diet():

    if "patient_id" not in session:
        return redirect(url_for("home"))

    patient_id = session["patient_id"]

    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT treatment FROM reports
            WHERE patient_id = %s
            ORDER BY id DESC LIMIT 1
        """, (patient_id,))
        tr = cursor.fetchone()
        treatment = tr["treatment"] if tr else None
    except Exception:
        treatment = None

    cursor.close()
    conn.close()

    return render_template("diet.html", treatment=treatment)

# ================= LOGOUT =================

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# ================= AUTO ROUTES =================

_explicit_pages = {
    "index1", "about", "service", "product",
    "checkout", "track-order", "login", "register",
    "doctor_dashboard", "analytics", "dashboard", "upload_report",
    "thyroid", "kidney", "skin", "diesisi", "piles",
    "impotency", "weight", "liver", "diabetes", "pcod",
    "asthama", "arthritis", "cancer", "corn",
    "book_appointment", "booking_confirmation",
    "personal_details", "settings", "medical_records",
    "view_report", "calendar", "doctor_calendar",
    "assign_tasks", "patient_progress", "diet",
}

template_dir = os.path.join(os.path.dirname(__file__), "medclinic_portal", "templates")

if os.path.isdir(template_dir):
    for file in os.listdir(template_dir):
        if file.endswith(".html"):
            name = file.replace(".html", "")
            if name not in _explicit_pages:
                route    = "/" + name
                endpoint = name.replace("-", "_")

                def make_view(template_name):
                    def view():
                        return render_template(template_name)
                    view.__name__ = template_name.replace(".html", "").replace("-", "_") + "_auto"
                    return view

                try:
                    app.add_url_rule(route, endpoint, make_view(file))
                except AssertionError:
                    pass

# ================= PLACE ORDER =================

@app.route("/place-order", methods=["POST"])
def place_order():

    data = request.get_json()

    if not data:
        return jsonify({"success": False, "message": "No data received."}), 400

    customer_name  = data.get("name",           "").strip()
    phone          = data.get("phone",          "").strip()
    email          = data.get("email",          "").strip()
    address        = data.get("address",        "").strip()
    city           = data.get("city",           "").strip()
    pincode        = data.get("pincode",        "").strip()
    payment_method = data.get("payment_method", "cod").strip()
    payment_id     = data.get("payment_id",     "").strip()
    payment_status = data.get("payment_status", "Pending").strip()
    subtotal       = float(data.get("subtotal",    0))
    gst            = float(data.get("gst",         0))
    delivery       = float(data.get("delivery",    0))
    grand_total    = float(data.get("grand_total", 0))
    coupon_code    = data.get("coupon_code",    "").strip()
    items          = data.get("items",          {})

    if not customer_name or not phone:
        return jsonify({"success": False, "message": "Name and phone are required."}), 400

    if not items:
        return jsonify({"success": False, "message": "Cart is empty."}), 400

    import time as _time
    order_id = "AYUR" + str(int(_time.time() * 1000))[-10:]

    try:
        conn   = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO orders
                (order_id, customer_name, phone, email, address, city, pincode,
                 payment_method, payment_id, payment_status,
                 subtotal, gst, delivery, grand_total, coupon_code, order_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s, %s, %s, %s)
        """, (
            order_id, customer_name, phone, email, address, city, pincode,
            payment_method, payment_id, payment_status,
            subtotal, gst, delivery, grand_total, coupon_code, "Processing"
        ))

        for pid, item in items.items():
            unit_price = float(item.get("price", 0))
            qty        = int(item.get("qty",   1))
            line_total = unit_price * qty
            cursor.execute("""
                INSERT INTO order_items
                    (order_id, product_id, product_name, quantity, unit_price, line_total, product_img)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                order_id,
                str(pid),
                item.get("name", "Unknown Product"),
                qty,
                unit_price,
                line_total,
                item.get("img", "")
            ))

        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({
            "success":  True,
            "order_id": order_id,
            "message":  "Order placed successfully!"
        })

    except Exception as e:
        print("Order DB Error:", e)
        return jsonify({
            "success": False,
            "message": "Database error. Please try again."
        }), 500

# ================= GET ORDER DETAILS =================

@app.route("/api/order/<order_id>")
def api_order(order_id):

    try:
        conn   = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM orders WHERE order_id = %s", (order_id,))
        order = cursor.fetchone()

        if not order:
            cursor.close()
            conn.close()
            return jsonify({"success": False, "message": "Order not found."}), 404

        cursor.execute("SELECT * FROM order_items WHERE order_id = %s", (order_id,))
        items = cursor.fetchall()

        cursor.close()
        conn.close()

        for key in ["subtotal", "gst", "delivery", "grand_total"]:
            if order.get(key) is not None:
                order[key] = float(order[key])
        for item in items:
            for key in ["unit_price", "line_total"]:
                if item.get(key) is not None:
                    item[key] = float(item[key])
        if order.get("created_at"):
            order["created_at"] = order["created_at"].strftime("%d %b %Y, %I:%M %p")

        return jsonify({"success": True, "order": order, "items": items})

    except Exception as e:
        print("Order fetch error:", e)
        return jsonify({"success": False, "message": str(e)}), 500

# ================= AUTO OPEN BROWSER =================

def open_browser():
    time.sleep(1)
    webbrowser.open("http://127.0.0.1:5000/")

# ================= RUN SERVER =================

if __name__ == "__main__":
    threading.Thread(target=open_browser).start()
    app.run(debug=True)