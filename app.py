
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
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)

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
    cursor.execute(
        "SHOW COLUMNS FROM students LIKE 'student_account_id'"
    )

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
# PDF HELPERS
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

    canvas.drawString(
        45, 25, "CareerAI - Student Career Report"
    )

    canvas.drawRightString(
        A4[0] - 45, 25, f"Page {document.page}"
    )

    canvas.restoreState()


def render_student_result(
    student,
    feedback_submitted=False,
    submitted_rating=None
):
    top_careers = recommend_top_careers(
        student["interest"],
        student["subject"]
    )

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


# --------------------------------------------------
# CAREER ROADMAP DATA
# --------------------------------------------------

def get_career_roadmap(career_name):
    details = career_data.get(career_name)

    if not details:
        return None

    raw_skills = details.get("skills", [])

    if isinstance(raw_skills, str):
        skills = [
            item.strip()
            for item in re.split(r"[,;\n]", raw_skills)
            if item.strip()
        ]

    elif isinstance(raw_skills, (list, tuple, set)):
        skills = [
            str(item).strip()
            for item in raw_skills
            if str(item).strip()
        ]

    else:
        skills = []

    if not skills:
        skills = [
            "Career Fundamentals",
            "Problem Solving",
            "Practical Skills",
            "Communication"
        ]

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
                "description": (
                    f"Study the fundamentals of {skill} "
                    f"and practice what you learn."
                ),
                "level": level,
                "resource": resource,
                "project": (
                    f"Create a small practical exercise using {skill}."
                    if level == "Beginner"
                    else f"Build a practical project using {skill}."
                )
            })

        return tasks

    beginner_tasks = create_tasks(
        skills[:4],
        "beginner",
        "Beginner"
    )

    intermediate_tasks = create_tasks(
        skills[4:8],
        "intermediate",
        "Intermediate"
    )

    advanced_tasks = create_tasks(
        skills[8:12],
        "advanced",
        "Advanced"
    )

    if not intermediate_tasks:
        intermediate_tasks = [{
            "id": "intermediate-0",
            "title": "Complete a practical exercise",
            "description": (
                "Apply your beginner knowledge to a practical task."
            ),
            "level": "Intermediate",
            "resource": resources[0],
            "project": "Create a small project related to your career."
        }]

    if not advanced_tasks:
        advanced_tasks = [{
            "id": "advanced-0",
            "title": "Create a portfolio project",
            "description": (
                "Build a complete project using your learned skills."
            ),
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
                "description": (
                    "Learn basic concepts and build your foundation."
                ),
                "tasks": beginner_tasks
            },
            {
                "title": "Intermediate",
                "description": (
                    "Practice skills and solve practical problems."
                ),
                "tasks": intermediate_tasks
            },
            {
                "title": "Advanced",
                "description": (
                    "Build complete projects and develop your portfolio."
                ),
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
# STUDENT REGISTRATION
# --------------------------------------------------

@app.route("/student/register", methods=["GET", "POST"])
def student_register():

    if request.method == "POST":

        student_name = request.form.get("student_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not re.fullmatch(r"[A-Za-z ]{2,100}", student_name):
            return render_template(
                "student_register.html",
                error="Please enter a valid name."
            )

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return render_template(
                "student_register.html",
                error="Please enter a valid email address."
            )

        if len(password) < 8:
            return render_template(
                "student_register.html",
                error="Password must contain at least 8 characters."
            )

        if password != confirm_password:
            return render_template(
                "student_register.html",
                error="Passwords do not match."
            )

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            ensure_student_accounts_table(cursor)

            cursor.execute(
                "SELECT id FROM student_accounts WHERE email = %s",
                (email,)
            )

            if cursor.fetchone():
                return render_template(
                    "student_register.html",
                    error="This email is already registered."
                )

            password_hash = generate_password_hash(password)

            cursor.execute("""
                INSERT INTO student_accounts
                (student_name, email, password_hash)
                VALUES (%s, %s, %s)
            """, (student_name, email, password_hash))

            connection.commit()

            return redirect(
                url_for("student_login", registered="1")
            )

        except mysql.connector.Error:
            if connection:
                connection.rollback()

            return "Database Error. Please check your database connection."

        finally:
            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template("student_register.html")


# --------------------------------------------------
# STUDENT LOGIN
# --------------------------------------------------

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

            cursor.execute("""
                SELECT *
                FROM student_accounts
                WHERE email = %s
            """, (email,))

            student = cursor.fetchone()

            if student and check_password_hash(
                student["password_hash"], password
            ):
                session.clear()

                session["student_account_id"] = student["id"]
                session["student_name"] = student["student_name"]
                session["student_email"] = student["email"]

                return redirect(url_for("student_dashboard"))

            return render_template(
                "student_login.html",
                error="Invalid email or password."
            )

        except mysql.connector.Error:
            return "Database Error. Please check your database connection."

        finally:
            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template(
        "student_login.html",
        registered=request.args.get("registered") == "1"
    )


# --------------------------------------------------
# STUDENT DASHBOARD
# --------------------------------------------------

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

        account_id = session["student_account_id"]

        cursor.execute("""
            SELECT id, student_name, education, interest,
                   subject, recommended_career, created_at
            FROM students
            WHERE student_account_id = %s
            ORDER BY id DESC
        """, (account_id,))

        records = cursor.fetchall()

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM students
            WHERE student_account_id = %s
        """, (account_id,))

        assessment_count = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT *
            FROM students
            WHERE student_account_id = %s
            ORDER BY id DESC
            LIMIT 1
        """, (account_id,))

        latest_assessment = cursor.fetchone()

        cursor.execute("""
            SELECT COUNT(*) AS total,
                   COALESCE(SUM(completed), 0) AS completed
            FROM roadmap_progress
            WHERE student_account_id = %s
        """, (account_id,))

        progress_stats = cursor.fetchone()

        total_tasks = progress_stats["total"] or 0
        completed_tasks = progress_stats["completed"] or 0

        overall_progress = (
            round((completed_tasks / total_tasks) * 100)
            if total_tasks else 0
        )

        return render_template(
            "student_dashboard.html",
            student_name=session.get("student_name"),
            student_email=session.get("student_email"),
            records=records,
            assessment_count=assessment_count,
            latest_assessment=latest_assessment,
            overall_progress=overall_progress,
            completed_tasks=completed_tasks,
            total_tasks=total_tasks
        )

    except mysql.connector.Error:
        return "Database Error. Please check your database connection."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# STUDENT LOGOUT
# --------------------------------------------------

@app.route("/student/logout")
@student_login_required
def student_logout():

    session.clear()

    return redirect(url_for("home"))


# --------------------------------------------------
# ASSESSMENT
# --------------------------------------------------

@app.route("/assessment")
def assessment():
    return render_template("assessment.html")


# --------------------------------------------------
# CAREERS
# --------------------------------------------------

@app.route("/careers")
def careers():
    return render_template(
        "careers.html",
        careers=career_data
    )


@app.route("/career/<career_name>")
def career_details(career_name):

    details = career_data.get(career_name)

    if details is None:
        abort(404)

    return render_template(
        "career_details.html",
        career=career_name,
        details=details
    )


# --------------------------------------------------
# CAREER ROADMAP PAGE
# --------------------------------------------------

@app.route("/career-roadmap/<career_name>")
@student_login_required
def career_roadmap(career_name):

    if career_name not in career_data:
        abort(404)

    roadmap_data = get_career_roadmap(career_name)

    if not roadmap_data:
        abort(404)

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        ensure_student_account_column(cursor)
        ensure_roadmap_table(cursor)

        connection.commit()

        account_id = session["student_account_id"]

        cursor.execute("""
            SELECT id
            FROM students
            WHERE student_account_id = %s
              AND recommended_career = %s
            LIMIT 1
        """, (account_id, career_name))

        if not cursor.fetchone():
            abort(403)

        cursor.execute("""
            SELECT task_id, completed
            FROM roadmap_progress
            WHERE student_account_id = %s
              AND career_name = %s
        """, (account_id, career_name))

        saved_progress = {
            str(row["task_id"]): bool(row["completed"])
            for row in cursor.fetchall()
        }

        all_tasks = [
            task
            for level in roadmap_data["levels"]
            for task in level["tasks"]
        ]

        completed_task_ids = {
            task_id
            for task_id, completed in saved_progress.items()
            if completed
        }

        completed_count = len(completed_task_ids)
        total_tasks = len(all_tasks)

        progress = (
            round((completed_count / total_tasks) * 100)
            if total_tasks else 0
        )

        return render_template(
            "career_roadmap.html",
            career=career_name,
            roadmap=roadmap_data["levels"],
            roadmap_data=roadmap_data,
            saved_progress=saved_progress,
            completed_tasks=completed_task_ids,
            completed_count=completed_count,
            completed_tasks_count=completed_count,
            total_tasks=total_tasks,
            total_count=total_tasks,
            progress=progress,
            current_progress=progress,
            progress_percentage=progress
        )

    except mysql.connector.Error:
        return "Database Error. Please check your database connection."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# SAVE ROADMAP PROGRESS
# --------------------------------------------------

@app.route(
    "/career-roadmap/<career_name>/save",
    methods=["POST"]
)
@student_login_required
def save_roadmap_progress(career_name):

    if career_name not in career_data:
        abort(404)

    roadmap_data = get_career_roadmap(career_name)

    if not roadmap_data:
        abort(404)

    all_tasks = [
        task
        for level in roadmap_data["levels"]
        for task in level["tasks"]
    ]

    valid_task_ids = {
        str(task["id"])
        for task in all_tasks
    }

    submitted_task_ids = set(
        request.form.getlist("task_ids")
    )

    submitted_task_ids = submitted_task_ids.intersection(
        valid_task_ids
    )

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        ensure_student_account_column(cursor)
        ensure_roadmap_table(cursor)

        account_id = session["student_account_id"]

        cursor.execute("""
            SELECT id
            FROM students
            WHERE student_account_id = %s
              AND recommended_career = %s
            LIMIT 1
        """, (account_id, career_name))

        if not cursor.fetchone():
            abort(403)

        for task in all_tasks:

            task_id = str(task["id"])

            completed = (
                1 if task_id in submitted_task_ids else 0
            )

            cursor.execute("""
                INSERT INTO roadmap_progress
                    (student_account_id, career_name, task_id, completed)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    completed = VALUES(completed)
            """, (
                account_id,
                career_name,
                task_id,
                completed
            ))

        connection.commit()

        return redirect(
            url_for(
                "career_roadmap",
                career_name=career_name,
                saved="1"
            )
        )

    except mysql.connector.Error:
        if connection:
            connection.rollback()

        return "Could not save roadmap progress. Please try again."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# SUBMIT ASSESSMENT
# --------------------------------------------------

@app.route("/submit", methods=["POST"])
def submit():

    student_name = request.form.get(
        "student_name", ""
    ).strip()

    education = request.form.get(
        "education", ""
    ).strip()

    interest = request.form.get(
        "interest", ""
    ).strip()

    subject = request.form.get(
        "subject", ""
    ).strip()

    if "student_account_id" in session:
        student_name = session.get(
            "student_name",
            student_name
        )

    allowed_education = [
        "Matric",
        "Intermediate",
        "BS"
    ]

    allowed_interests = [
        "Programming",
        "Data Analysis",
        "Designing",
        "Cybersecurity"
    ]

    allowed_subjects = [
        "Computer Science",
        "Mathematics",
        "Physics",
        "Arts"
    ]

    if not re.fullmatch(r"[A-Za-z ]{2,100}", student_name):
        return "Invalid Name! Please enter letters only.", 400

    if education not in allowed_education:
        return "Please select a valid education.", 400

    if interest not in allowed_interests:
        return "Please select a valid interest.", 400

    if subject not in allowed_subjects:
        return "Please select a valid subject.", 400

    top_careers = recommend_top_careers(
        interest,
        subject
    )

    if not top_careers:
        return "No career recommendations found.", 500

    career = top_careers[0]["career"]

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        ensure_history_table(cursor)
        ensure_student_account_column(cursor)

        cursor.execute("""
            INSERT INTO students
            (
                student_name,
                education,
                interest,
                subject,
                recommended_career,
                student_account_id
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            student_name,
            education,
            interest,
            subject,
            career,
            session.get("student_account_id")
        ))

        student_id = cursor.lastrowid

        first = top_careers[0] if len(top_careers) > 0 else {}
        second = top_careers[1] if len(top_careers) > 1 else {}
        third = top_careers[2] if len(top_careers) > 2 else {}

        cursor.execute("""
            INSERT INTO career_history
            (
                student_id,
                student_name,
                education,
                interest,
                subject,
                first_career,
                first_percentage,
                second_career,
                second_percentage,
                third_career,
                third_percentage
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            student_id,
            student_name,
            education,
            interest,
            subject,
            first.get("career"),
            first.get("matching_percentage", 0),
            second.get("career"),
            second.get("matching_percentage", 0),
            third.get("career"),
            third.get("matching_percentage", 0)
        ))

        connection.commit()

        student = {
            "id": student_id,
            "student_name": student_name,
            "education": education,
            "interest": interest,
            "subject": subject
        }

        return render_student_result(student)

    except mysql.connector.Error:
        if connection:
            connection.rollback()

        return (
            "Database Error. Please check your database "
            "connection and students table."
        ), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# SUBMIT OR UPDATE STUDENT FEEDBACK
# --------------------------------------------------

@app.route("/submit_feedback", methods=["POST"])
def submit_feedback():

    student_id = request.form.get("student_id", "").strip()
    rating_value = request.form.get("rating", "").strip()
    feedback_text = request.form.get("feedback", "").strip()

    if not student_id.isdigit():
        return "Invalid student record.", 400

    try:
        rating = int(rating_value)
    except (TypeError, ValueError):
        return "Please select a valid star rating.", 400

    if rating < 1 or rating > 5:
        return "Rating must be between 1 and 5.", 400

    if len(feedback_text) > 1000:
        return "Feedback cannot exceed 1000 characters.", 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        ensure_feedback_table(cursor)

        cursor.execute("""
            SELECT *
            FROM students
            WHERE id = %s
        """, (int(student_id),))

        student = cursor.fetchone()

        if not student:
            abort(404)

        if student.get("student_account_id") is not None:

            if session.get("student_account_id") != student["student_account_id"]:
                abort(403)

        cursor.execute("""
            INSERT INTO student_feedback
                (student_id, student_name, rating, feedback)
            VALUES (%s, %s, %s, %s)

            ON DUPLICATE KEY UPDATE
                student_name = VALUES(student_name),
                rating = VALUES(rating),
                feedback = VALUES(feedback),
                created_at = CURRENT_TIMESTAMP

        """, (
            student["id"],
            student["student_name"],
            rating,
            feedback_text
        ))

        connection.commit()

        return render_student_result(
            student,
            feedback_submitted=True,
            submitted_rating=rating
        )

    except mysql.connector.Error:
        if connection:
            connection.rollback()

        return (
            "Database Error. Please check your database connection."
        ), 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# ADMIN LOGIN
# --------------------------------------------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if "admin_id" in session:
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin_username = os.environ.get("ADMIN_USERNAME", "admin")
        admin_password = os.environ.get("ADMIN_PASSWORD", "")

        if (
            username == admin_username
            and admin_password
            and password == admin_password
        ):
            session.clear()
            session["admin_id"] = 1
            session["admin_username"] = username

            return redirect(url_for("admin_dashboard"))

        return render_template(
            "admin_login.html",
            error="Invalid username or password."
        )

    return render_template("admin_login.html")


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@app.route("/admin/dashboard")
@login_required
def admin_dashboard():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        ensure_students_table(cursor)
        ensure_feedback_table(cursor)
        connection.commit()

        cursor.execute("""
            SELECT COUNT(*) AS total_students
            FROM students
        """)
        total_students = cursor.fetchone()["total_students"]

        cursor.execute("""
            SELECT education, COUNT(*) AS total
            FROM students
            GROUP BY education
        """)
        education_stats = cursor.fetchall()

        cursor.execute("""
            SELECT interest, COUNT(*) AS total
            FROM students
            GROUP BY interest
        """)
        interest_stats = cursor.fetchall()

        cursor.execute("""
            SELECT recommended_career, COUNT(*) AS total
            FROM students
            GROUP BY recommended_career
            ORDER BY total DESC
        """)
        career_stats = cursor.fetchall()

        cursor.execute("""
            SELECT *
            FROM students
            ORDER BY id DESC
            LIMIT 5
        """)
        recent_students = cursor.fetchall()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_feedback,
                COALESCE(AVG(rating), 0) AS average_rating
            FROM student_feedback
        """)
        feedback_stats = cursor.fetchone()

        cursor.execute("""
            SELECT *
            FROM student_feedback
            ORDER BY created_at DESC, id DESC
            LIMIT 5
        """)
        latest_feedback = cursor.fetchall()

        cursor.execute("""
            SELECT rating, COUNT(*) AS total
            FROM student_feedback
            GROUP BY rating
            ORDER BY rating DESC
        """)
        rating_stats = cursor.fetchall()

        return render_template(
            "admin_dashboard.html",
            total_students=total_students,
            education_stats=education_stats,
            interest_stats=interest_stats,
            career_stats=career_stats,
            recent_students=recent_students,
            feedback_stats=feedback_stats,
            latest_feedback=latest_feedback,
            rating_stats=rating_stats
        )

    except mysql.connector.Error:
        return "Database Error. Please check your database connection."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# STUDENT RECORDS - ADMIN
# --------------------------------------------------

@app.route("/students")
@login_required
def students():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM students ORDER BY id DESC"
        )

        records = cursor.fetchall()

        return render_template(
            "students.html",
            records=records
        )

    except mysql.connector.Error:
        return "Database Error. Please check your database connection."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# CAREER HISTORY - ADMIN
# --------------------------------------------------

@app.route("/career-history")
@login_required
def career_history():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        ensure_history_table(cursor)
        connection.commit()

        cursor.execute("""
            SELECT *
            FROM career_history
            ORDER BY created_at DESC, id DESC
        """)

        history_records = cursor.fetchall()

        return render_template(
            "career_history.html",
            history_records=history_records
        )

    except mysql.connector.Error:
        return "Database Error. Please check your database connection."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# EXPORT STUDENTS TO EXCEL
# --------------------------------------------------

@app.route("/export_students")
@login_required
def export_students():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, student_name, education, interest,
                   subject, recommended_career, created_at
            FROM students
            ORDER BY id DESC
        """)

        records = cursor.fetchall()

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Student Records"

        sheet.append([
            "ID",
            "Student Name",
            "Education",
            "Interest",
            "Favorite Subject",
            "Recommended Career",
            "Created At"
        ])

        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color="101D35",
                end_color="101D35",
                fill_type="solid"
            )
            cell.alignment = Alignment(horizontal="center")

        for student in records:
            sheet.append([
                student["id"],
                student["student_name"],
                student["education"],
                student["interest"],
                student["subject"],
                student["recommended_career"],
                str(student["created_at"])
            ])

        for column in sheet.columns:
            max_length = max(
                len(str(cell.value or ""))
                for cell in column
            )

            sheet.column_dimensions[
                column[0].column_letter
            ].width = max_length + 4

        output = BytesIO()
        workbook.save(output)
        output.seek(0)

        return send_file(
            output,
            as_attachment=True,
            download_name="CareerAI_Student_Records.xlsx",
            mimetype=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )

    except mysql.connector.Error:
        return "Database Error. Please check your database connection."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# DELETE STUDENT RECORD, HISTORY AND FEEDBACK
# --------------------------------------------------

@app.route("/delete_student/<int:student_id>", methods=["POST"])
@login_required
def delete_student(student_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        ensure_history_table(cursor)
        ensure_feedback_table(cursor)

        cursor.execute(
            "DELETE FROM student_feedback WHERE student_id = %s",
            (student_id,)
        )

        cursor.execute(
            "DELETE FROM career_history WHERE student_id = %s",
            (student_id,)
        )

        cursor.execute(
            "DELETE FROM students WHERE id = %s",
            (student_id,)
        )

        connection.commit()

        return redirect(url_for("students"))

    except mysql.connector.Error:
        if connection:
            connection.rollback()

        return "Database Error. Please check your database connection."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# INDIVIDUAL STUDENT PROFILE - ADMIN
# --------------------------------------------------

@app.route("/student/<int:student_id>")
@login_required
def student_profile(student_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        ensure_history_table(cursor)
        connection.commit()

        cursor.execute(
            "SELECT * FROM students WHERE id = %s",
            (student_id,)
        )

        student = cursor.fetchone()

        if not student:
            abort(404)

        cursor.execute("""
            SELECT *
            FROM career_history
            WHERE student_id = %s
            ORDER BY created_at DESC, id DESC
        """, (student_id,))

        history_records = cursor.fetchall()

        return render_template(
            "student_profile.html",
            student=student,
            history_records=history_records
        )

    except mysql.connector.Error:
        return "Database Error. Please check your database connection."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# STUDENT PROFILE PDF
# --------------------------------------------------

@app.route("/student/<int:student_id>/pdf")
@login_required
def download_student_pdf(student_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        ensure_history_table(cursor)
        connection.commit()

        cursor.execute(
            "SELECT * FROM students WHERE id = %s",
            (student_id,)
        )

        student = cursor.fetchone()

        if not student:
            abort(404)

        cursor.execute("""
            SELECT *
            FROM career_history
            WHERE student_id = %s
            ORDER BY created_at DESC, id DESC
        """, (student_id,))

        history_records = cursor.fetchall()

        output = BytesIO()

        document = SimpleDocTemplate(
            output,
            pagesize=A4,
            rightMargin=45,
            leftMargin=45,
            topMargin=45,
            bottomMargin=55
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "CareerAITitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=25,
            leading=30,
            textColor=colors.HexColor("#101D35"),
            alignment=TA_CENTER,
            spaceAfter=8
        )

        subtitle_style = ParagraphStyle(
            "CareerAISubtitle",
            parent=styles["Normal"],
            fontSize=10,
            textColor=colors.HexColor("#718096"),
            alignment=TA_CENTER,
            spaceAfter=22
        )

        heading_style = ParagraphStyle(
            "CareerAIHeading",
            parent=styles["Heading2"],
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#101D35"),
            spaceBefore=14,
            spaceAfter=10
        )

        normal_style = ParagraphStyle(
            "CareerAINormal",
            parent=styles["Normal"],
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#26364B")
        )

        story = [
            Paragraph("CareerAI", title_style),
            Paragraph(
                "STUDENT CAREER ASSESSMENT REPORT",
                subtitle_style
            ),
            Paragraph(
                "Personal & Academic Information",
                heading_style
            )
        ]

        profile_data = [
            ["Student ID", pdf_text(student.get("id"))],
            ["Student Name", pdf_text(student.get("student_name"))],
            ["Education Level", pdf_text(student.get("education"))],
            ["Interest Area", pdf_text(student.get("interest"))],
            ["Favorite Subject", pdf_text(student.get("subject"))],
            [
                "Recommended Career",
                pdf_text(student.get("recommended_career"))
            ],
            ["Assessment Date", pdf_text(student.get("created_at"))]
        ]

        profile_table = Table(
            profile_data,
            colWidths=[145, 345]
        )

        profile_table.setStyle(TableStyle([
            (
                "BACKGROUND",
                (0, 0), (0, -1),
                colors.HexColor("#EAF0F5")
            ),
            (
                "TEXTCOLOR",
                (0, 0), (0, -1),
                colors.HexColor("#101D35")
            ),
            (
                "TEXTCOLOR",
                (1, 0), (1, -1),
                colors.HexColor("#26364B")
            ),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            (
                "GRID",
                (0, 0), (-1, -1),
                0.5,
                colors.HexColor("#DCE5EC")
            ),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
            ("LEFTPADDING", (0, 0), (-1, -1), 10)
        ]))

        story.append(profile_table)
        story.append(Spacer(1, 15))

        story.append(
            Paragraph(
                "Career Recommendation History",
                heading_style
            )
        )

        if history_records:

            for index, record in enumerate(history_records, start=1):

                story.append(
                    Paragraph(
                        f"Assessment {index}",
                        ParagraphStyle(
                            f"AssessmentHeading{index}",
                            parent=normal_style,
                            fontName="Helvetica-Bold",
                            fontSize=11,
                            textColor=colors.HexColor("#101D35"),
                            spaceBefore=8,
                            spaceAfter=6
                        )
                    )
                )

                history_data = [
                    ["Recommendation", "Career", "Matching"],
                    [
                        "1st",
                        Paragraph(
                            pdf_text(record.get("first_career")),
                            normal_style
                        ),
                        f"{record.get('first_percentage') or 0}%"
                    ],
                    [
                        "2nd",
                        Paragraph(
                            pdf_text(record.get("second_career")),
                            normal_style
                        ),
                        f"{record.get('second_percentage') or 0}%"
                    ],
                    [
                        "3rd",
                        Paragraph(
                            pdf_text(record.get("third_career")),
                            normal_style
                        ),
                        f"{record.get('third_percentage') or 0}%"
                    ]
                ]

                history_table = Table(
                    history_data,
                    colWidths=[95, 295, 100],
                    repeatRows=1
                )

                history_table.setStyle(TableStyle([
                    (
                        "BACKGROUND",
                        (0, 0), (-1, 0),
                        colors.HexColor("#101D35")
                    ),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    (
                        "GRID",
                        (0, 0), (-1, -1),
                        0.5,
                        colors.HexColor("#DCE5EC")
                    ),
                    (
                        "BACKGROUND",
                        (0, 1), (-1, -1),
                        colors.HexColor("#F7FAFC")
                    ),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7)
                ]))

                story.append(history_table)
                story.append(Spacer(1, 6))

                story.append(
                    Paragraph(
                        f"Recorded on: {pdf_text(record.get('created_at'))}",
                        ParagraphStyle(
                            f"DateStyle{index}",
                            parent=normal_style,
                            fontSize=8,
                            textColor=colors.HexColor("#718096"),
                            spaceAfter=10
                        )
                    )
                )

        else:
            story.append(
                Paragraph(
                    "No career recommendation history found.",
                    normal_style
                )
            )

        story.append(Spacer(1, 20))

        story.append(
            Paragraph(
                "This report was generated by CareerAI. Career "
                "recommendations are based on the assessment "
                "information provided by the student.",
                ParagraphStyle(
                    "Disclaimer",
                    parent=normal_style,
                    fontSize=8,
                    textColor=colors.HexColor("#718096"),
                    alignment=TA_CENTER
                )
            )
        )

        document.build(
            story,
            onFirstPage=add_pdf_footer,
            onLaterPages=add_pdf_footer
        )

        output.seek(0)

        safe_name = re.sub(
            r"[^A-Za-z0-9_-]+",
            "_",
            str(student.get("student_name", "Student"))
        ).strip("_")

        return send_file(
            output,
            as_attachment=True,
            download_name=(
                f"CareerAI_Student_{student_id}_{safe_name}.pdf"
            ),
            mimetype="application/pdf"
        )

    except mysql.connector.Error:
        return "Database Error. Please check your database connection."

    except Exception:
        return "PDF Generation Error. Please check the student record."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# ADMIN FEEDBACK MANAGEMENT
# --------------------------------------------------

@app.route("/admin/feedback")
@login_required
def admin_feedback():

    search_query = request.args.get("q", "").strip()
    selected_rating = request.args.get("rating", "").strip()

    if selected_rating and selected_rating not in ["1", "2", "3", "4", "5"]:
        selected_rating = ""

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        ensure_feedback_table(cursor)
        connection.commit()

        conditions = []
        values = []

        if search_query:
            conditions.append(
                "(student_name LIKE %s OR feedback LIKE %s)"
            )

            search_value = f"%{search_query}%"
            values.extend([search_value, search_value])

        if selected_rating:
            conditions.append("rating = %s")
            values.append(int(selected_rating))

        where_clause = (
            "WHERE " + " AND ".join(conditions)
            if conditions else ""
        )

        cursor.execute(f"""
            SELECT id, student_id, student_name,
                   rating, feedback, created_at
            FROM student_feedback
            {where_clause}
            ORDER BY created_at DESC, id DESC
        """, tuple(values))

        feedback_records = cursor.fetchall()

        cursor.execute(
            "SELECT COUNT(*) AS total FROM student_feedback"
        )

        total_feedback = cursor.fetchone()["total"]

        return render_template(
            "feedback.html",
            feedback_records=feedback_records,
            search_query=search_query,
            selected_rating=selected_rating,
            total_feedback=total_feedback
        )

    except mysql.connector.Error:
        return "Database Error. Please check your database connection."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# DELETE FEEDBACK
# --------------------------------------------------

@app.route(
    "/admin/feedback/delete/<int:feedback_id>",
    methods=["POST"]
)
@login_required
def delete_feedback(feedback_id):

    connection = None
    cursor = None

    search_query = request.form.get("q", "").strip()
    selected_rating = request.form.get("rating", "").strip()

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        ensure_feedback_table(cursor)

        cursor.execute(
            "DELETE FROM student_feedback WHERE id = %s",
            (feedback_id,)
        )

        connection.commit()

        return redirect(url_for(
            "admin_feedback",
            q=search_query,
            rating=selected_rating
        ))

    except mysql.connector.Error:
        if connection:
            connection.rollback()

        return "Database Error. Please check your database connection."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# ADMIN LOGOUT
# --------------------------------------------------

@app.route("/admin/logout")
@login_required
def admin_logout():

    session.clear()

    return redirect(url_for("admin_login"))


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
