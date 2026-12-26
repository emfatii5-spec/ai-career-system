import os
import re
from flask import Flask, render_template, request
import mysql.connector
from career_data import recommend_career, career_data

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "career-ai-default-secret")


# MySQL Database Connection (Render + Aiven Environment Variables)
def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", 3306)),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", "imanrasheed@12??"),
        database=os.environ.get("DB_NAME", "career_ai"),
        connection_timeout=10
    )


# Ensure students table exists automatically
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


# Home Page
@app.route('/')
def home():
    return render_template('index.html')


# Assessment Page
@app.route('/assessment')
def assessment():
    return render_template('assessment.html')


# All Careers Page
@app.route('/careers')
def careers():
    return render_template(
        'careers.html',
        careers=career_data
    )


# Submit Assessment
@app.route('/submit', methods=['POST'])
def submit():
    student_name = request.form.get('student_name', '').strip()
    education = request.form.get('education', '').strip()
    interest = request.form.get('interest', '').strip()
    subject = request.form.get('subject', '').strip()

    # Allowed values
    allowed_education = ["Matric", "Intermediate", "BS"]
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

    # Server-side validation
    if not re.fullmatch(r"[A-Za-z ]{2,100}", student_name):
        return "Invalid Name! Please enter letters only.", 400

    if education not in allowed_education:
        return "Please select a valid education.", 400

    if interest not in allowed_interests:
        return "Please select a valid interest.", 400

    if subject not in allowed_subjects:
        return "Please select a valid subject.", 400

    # Career Recommendation
    career, score, career_details = recommend_career(
        interest, subject
    )

    matching_percentage = round((score / 3) * 100)

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Table khud bana dega agar Aiven mein mojood na ho
        ensure_students_table(cursor)

        query = """
        INSERT INTO students
        (student_name, education, interest, subject, recommended_career)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            student_name,
            education,
            interest,
            subject,
            career
        )

        cursor.execute(query, values)
        connection.commit()

        return render_template(
            'result.html',
            student_name=student_name,
            education=education,
            interest=interest,
            subject=subject,
            career=career,
            score=score,
            matching_percentage=matching_percentage,
            career_details=career_details
        )

    except mysql.connector.Error as error:
        return f"Database Error: {error}", 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

@app.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    return "Thank you for your feedback! <a href='/'>Go Back Home</a>"

# Student Records Page
@app.route('/students')
def students():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Table khud bana dega agar Aiven mein mojood na ho
        ensure_students_table(cursor)

        cursor.execute("SELECT * FROM students")
        records = cursor.fetchall()

        return render_template(
            'students.html',
            records=records
        )

    except mysql.connector.Error as error:
        return f"Database Error: {error}", 500

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
