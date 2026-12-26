import os
import re
from io import BytesIO
from functools import wraps
from xml.sax.saxutils import escape

import mysql.connector
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, send_file, abort
)
from werkzeug.security import check_password_hash, generate_password_hash
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

from career_data import recommend_top_careers, career_data


app = Flask(__name__)
app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "careerai-development-key-change-before-deployment"
)


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", 3306)),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", "imanrasheed@12??"),
        database=os.environ.get("DB_NAME", "defaultdb"),
        connection_timeout=10
    )


# --------------------------------------------------
# DATABASE TABLES
# --------------------------------------------------

def ensure_students_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_name VARCHAR(100) NOT NULL,
            education VARCHAR(50) NOT NULL,
            interest VARCHAR(100) NOT NULL,
            subject VARCHAR(100) NOT NULL,
            recommended_career VARCHAR(255),
            student_account_id INT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)


def ensure_history_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS career_history (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id INT NOT NULL,
            student_name VARCHAR(100) NOT NULL,
            education VARCHAR(50) NOT NULL,
            interest VARCHAR(100) NOT NULL,
            subject VARCHAR(100) NOT NULL,
            first_career VARCHAR(255),
            first_percentage INT,
            second_career VARCHAR(255),
            second_percentage INT,
            third_career VARCHAR(255),
            third_percentage INT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)


def ensure_feedback_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_feedback (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id INT NOT NULL UNIQUE,
            student_name VARCHAR(100) NOT NULL,
            rating TINYINT NOT NULL,
            feedback TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT chk_feedback_rating
                CHECK (rating BETWEEN 1 AND 5)
        )
    """)


def ensure_student_accounts_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_accounts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_name VARCHAR(100) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)


def ensure_student_account_column(cursor):
    ensure_students_table(cursor)
    cursor.execute("SHOW COLUMNS FROM students LIKE 'student_account_id'")
    if not cursor.fetchone():
        cursor.execute("""
            ALTER TABLE students
            ADD COLUMN student_account_id INT NULL
        """)


def ensure_roadmap_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS roadmap_progress (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_account_id INT NOT NULL,
            career_name VARCHAR(255) NOT NULL,
            task_id VARCHAR(100) NOT NULL,
            completed TINYINT(1) NOT NULL DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ON UPDATE CURRENT_TIMESTAMP,
            UNIQUE KEY unique_student_task
                (student_account_id, career_name, task_id)
        )
    """)


# --------------------------------------------------
# LOGIN DECORATORS
# --------------------------------------------------

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "admin_id" not in session:
            return redirect(url_for("admin_login"))
        return function(*args, **kwargs)
    return wrapper


def student_login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "student_account_id" not in session:
            return redirect(url_for("student_login"))
        return function(*args, **kwargs)
    return wrapper


# --------------------------------------------------
# HELPERS
# --------------------------------------------------

def pdf_text(value):
    if value is None or str(value).strip() == "":
        return "N/A"
    return escape(str(value))


def add_pdf_footer(canvas, document):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#18B6A4"))
    canvas.line(45, 38, A4[0] - 45, 38)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#718096"))
    canvas.drawString(45, 25, "CareerAI - Student Career Report")
    canvas.drawRightString(A4[0] - 45, 25, f"Page {document.page}")
    canvas.restoreState()


def render_student_result(student, feedback_submitted=False, submitted_rating=None):
    top_careers = recommend_top_careers(student["interest"], student["subject"])
    if not top_careers:
        return "No career recommendations found.", 500

    return render_template(
        "result.html",
        student_id=student["id"],
        student_name=student["student_name"],
        education=student["education"],
        interest=student["interest"],
        subject=student["subject"],
        career=top_careers[0]["career"],
        score=top_careers[0]["score"],
        matching_percentage=top_careers[0]["matching_percentage"],
        career_details=top_careers[0]["career_details"],
        top_careers=top_careers,
        feedback_submitted=feedback_submitted,
        submitted_rating=submitted_rating
    )


def get_career_roadmap(career_name):
    details = career_data.get(career_name)
    if not details:
        return None

    raw_skills = details.get("skills", [])
    if isinstance(raw_skills, str):
        skills = [item.strip() for item in re.split(r"[,;\n]", raw_skills) if item.strip()]
    elif isinstance(raw_skills, (list, tuple, set)):
        skills = [str(item).strip() for item in raw_skills if str(item).strip()]
    else:
        skills = []

    if not skills:
        skills = ["Career Fundamentals", "Problem Solving", "Practical Skills", "Communication"]

    skills = skills[:12]

    resources = [
        {
            "name": "freeCodeCamp",
            "url": "https://www.freecodecamp.org/",
            "description": "Free technology and programming lessons."
        },
        {
            "name": "Khan Academy",
            "url": "https://www.khanacademy.org/",
            "description": "Free educational lessons."
        },
        {
            "name": "Coursera",
            "url": "https://www.coursera.org/",
            "description": "Explore online courses."
        },
        {
            "name": "YouTube",
            "url": "https://www.youtube.com/",
            "description": "Find tutorials and demonstrations."
        }
    ]

    def create_tasks(skill_list, prefix, level):
        tasks = []
        for index, skill in enumerate(skill_list):
            resource = resources[index % len(resources)]
            tasks.append({
                "id": f"{prefix}-{index}",
                "title": f"Learn {skill}",
                "description": f"Study the fundamentals of {skill} and practice what you learn.",
                "level": level,
                "resource": resource,
                "project": (
                    f"Create a small practical exercise using {skill}."
                    if level == "Beginner"
                    else f"Build a practical project using {skill}."
                )
            })
        return tasks

    beginner_tasks = create_tasks(skills[:4], "beginner", "Beginner")
    intermediate_tasks = create_tasks(skills[4:8], "intermediate", "Intermediate")
    advanced_tasks = create_tasks(skills[8:12], "advanced", "Advanced")

    if not intermediate_tasks:
        intermediate_tasks = [{
            "id": "intermediate-0",
            "title": "Complete a practical exercise",
            "description": "Apply your beginner knowledge to a practical task.",
            "level": "Intermediate",
            "resource": resources[0],
            "project": "Create a small project related to your career."
        }]

    if not advanced_tasks:
        advanced_tasks = [{
            "id": "advanced-0",
            "title": "Create a portfolio project",
            "description": "Build a complete project using your learned skills.",
            "level": "Advanced",
            "resource": resources[2],
            "project": "Create and document a portfolio project."
        }]

    return {
        "career": career_name,
        "description": details.get("description", ""),
        "skills": skills,
        "levels": [
            {
                "title": "Beginner",
                "description": "Learn basic concepts and build your foundation.",
                "tasks": beginner_tasks
            },
            {
                "title": "Intermediate",
                "description": "Practice skills and solve practical problems.",
                "tasks": intermediate_tasks
            },
            {
                "title": "Advanced",
                "description": "Build complete projects and develop your portfolio.",
                "tasks": advanced_tasks
            }
        ],
        "resources": resources
    }


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


app.add_url_rule("/", endpoint="index", view_func=home)


# --------------------------------------------------
# STUDENT REGISTRATION & LOGIN
# --------------------------------------------------

@app.route("/student/register", methods=["GET", "POST"])
def student_register():
    if request.method == "POST":
        student_name = request.form.get("student_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not re.fullmatch(r"[A-Za-z ]{2,100}", student_name):
            return render_template("student_register.html", error="Please enter a valid name.")

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return render_template("student_register.html", error="Please enter a valid email address.")

        if len(password) < 8:
            return render_template("student_register.html", error="Password must contain at least 8 characters.")

        if password != confirm_password:
            return render_template("student_register.html", error="Passwords do not match.")

        connection = None
        cursor = None
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            ensure_student_accounts_table(cursor)

            cursor.execute("SELECT id FROM student_accounts WHERE email = %s", (email,))
            if cursor.fetchone():
                return render_template("student_register.html", error="This email is already registered.")

            password_hash = generate_password_hash(password)
            cursor.execute("""
                INSERT INTO student_accounts (student_name, email, password_hash)
                VALUES (%s, %s, %s)
            """, (student_name, email, password_hash))
            connection.commit()

            return redirect(url_for("student_login", registered="1"))

        except mysql.connector.Error as error:
            if connection:
                connection.rollback()
            return f"Database Error: {error}", 500
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()

    return render_template("student_register.html")


@app.route("/student/login", methods=["GET", "POST"])
def student_login():
    if "student_account_id" in session:
        return redirect(url_for("student_dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = None
        cursor = None
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            ensure_student_accounts_table(cursor)

            cursor.execute("SELECT * FROM student_accounts WHERE email = %s", (email,))
            student = cursor.fetchone()

            if student and check_password_hash(student["password_hash"], password):
                session.clear()
                session["student_account_id"] = student["id"]
                session["student_name"] = student["student_name"]
                session["student_email"] = student["email"]
                return redirect(url_for("student_dashboard"))

            return render_template("student_login.html", error="Invalid email or password.")

        except mysql.connector.Error as error:
            return f"Database Error: {error}", 500
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()

    return render_template("student_login.html", registered=request.args.get("registered") == "1")


@app.route("/student/dashboard")
@student_login_required
def student_dashboard():
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        ensure_student_accounts_table(cursor)
        ensure_student_account_column(cursor)
        ensure_history_table(cursor)
        ensure_roadmap_table(cursor)
        connection.commit()
