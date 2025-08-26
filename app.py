from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
import os

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-key")
# Use DATABASE_URL if provided (e.g., on Render/Heroku); otherwise default to local SQLite file
db_url = os.environ.get("DATABASE_URL", f"sqlite:///{os.path.join(os.path.dirname(__file__), 'student_tracker.db')}")
# Heroku sometimes provides a postgres URL starting with 'postgres://', which SQLAlchemy expects as 'postgresql://'
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# --- Models ---
class Student(db.Model):
    __tablename__ = "students"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    roll_number = db.Column(db.String(50), nullable=False, unique=True)
    grades = db.relationship("Grade", backref="student", cascade="all, delete-orphan", lazy=True)

    def average(self):
        if not self.grades:
            return None
        scores = [g.score for g in self.grades if g.score is not None]
        return round(sum(scores) / len(scores), 2) if scores else None


class Grade(db.Model):
    __tablename__ = "grades"
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Float, nullable=False)  # 0-100
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)

# Create tables if they don't exist
with app.app_context():
    db.create_all()

# --- Helper functions ---
def valid_score(value):
    try:
        v = float(value)
        return 0 <= v <= 100
    except Exception:
        return False

def subject_class_average(subject):
    scores = [g.score for g in Grade.query.filter_by(subject=subject).all()]
    if not scores:
        return None
    return round(sum(scores) / len(scores), 2)

def subject_topper(subject):
    # Returns (student, grade) for highest score in subject
    grade = Grade.query.filter_by(subject=subject).order_by(Grade.score.desc()).first()
    if not grade:
        return None, None
    return grade.student, grade

def all_subjects():
    # Distinct subjects present in DB
    rows = db.session.execute(db.text("SELECT DISTINCT subject FROM grades")).fetchall()
    return [r[0] for r in rows]

# --- Routes ---
@app.route("/")
def index():
    students = Student.query.order_by(Student.roll_number.asc()).all()
    return render_template("index.html", students=students)

@app.route("/students/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        roll_number = request.form.get("roll_number", "").strip()
        if not name or not roll_number:
            flash("Name and Roll Number are required.", "danger")
            return redirect(url_for("add_student"))
        s = Student(name=name, roll_number=roll_number)
        db.session.add(s)
        try:
            db.session.commit()
            flash("Student added successfully.", "success")
            return redirect(url_for("index"))
        except IntegrityError:
            db.session.rollback()
            flash("Roll number must be unique. That roll number already exists.", "danger")
            return redirect(url_for("add_student"))
    return render_template("add_student.html")

@app.route("/students/<int:student_id>")
def student_detail(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template("student_detail.html", student=student)

@app.route("/students/<int:student_id>/delete", methods=["POST"])
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted.", "warning")
    return redirect(url_for("index"))

@app.route("/grades/add/<int:student_id>", methods=["GET", "POST"])
def add_grade(student_id):
    student = Student.query.get_or_404(student_id)
    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        score = request.form.get("score", "").strip()
        if not subject or not valid_score(score):
            flash("Subject is required and score must be a number between 0 and 100.", "danger")
            return redirect(url_for("add_grade", student_id=student.id))
        g = Grade(subject=subject, score=float(score), student=student)
        db.session.add(g)
        db.session.commit()
        flash("Grade added.", "success")
        return redirect(url_for("student_detail", student_id=student.id))
    return render_template("add_grade.html", student=student)

@app.route("/grades/<int:grade_id>/edit", methods=["GET", "POST"])
def edit_grade(grade_id):
    grade = Grade.query.get_or_404(grade_id)
    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        score = request.form.get("score", "").strip()
        if not subject or not valid_score(score):
            flash("Subject is required and score must be a number between 0 and 100.", "danger")
            return redirect(url_for("edit_grade", grade_id=grade.id))
        grade.subject = subject
        grade.score = float(score)
        db.session.commit()
        flash("Grade updated.", "success")
        return redirect(url_for("student_detail", student_id=grade.student_id))
    return render_template("edit_grade.html", grade=grade)

@app.route("/grades/<int:grade_id>/delete", methods=["POST"])
def delete_grade(grade_id):
    grade = Grade.query.get_or_404(grade_id)
    sid = grade.student_id
    db.session.delete(grade)
    db.session.commit()
    flash("Grade deleted.", "warning")
    return redirect(url_for("student_detail", student_id=sid))

@app.route("/reports", methods=["GET", "POST"])
def reports():
    subjects = all_subjects()
    selected_subject = None
    class_avg = None
    topper_student = None
    topper_grade = None

    if request.method == "POST":
        selected_subject = request.form.get("subject")
        if selected_subject:
            class_avg = subject_class_average(selected_subject)
            topper_student, topper_grade = subject_topper(selected_subject)

    return render_template("reports.html",
                           subjects=subjects,
                           selected_subject=selected_subject,
                           class_avg=class_avg,
                           topper_student=topper_student,
                           topper_grade=topper_grade)

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
