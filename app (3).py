from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    roll = db.Column(db.String(20), unique=True, nullable=False)
    student_class = db.Column(db.String(50))
    score = db.Column(db.Float, default=0)
    attendance = db.Column(db.Float, default=0)

@app.route("/api/students", methods=["GET"])
def get_students():
    data = Student.query.all()
    return jsonify([{
        "id": s.id,
        "name": s.name,
        "roll": s.roll,
        "class": s.student_class,
        "score": s.score,
        "attendance": s.attendance
    } for s in data])

@app.route("/api/students", methods=["POST"])
def add_student():
    data = request.json
    student = Student(
        name=data["name"],
        roll=data["roll"],
        student_class=data.get("class"),
        score=data.get("score", 0),
        attendance=data.get("attendance", 0)
    )
    db.session.add(student)
    db.session.commit()
    return jsonify({"message": "Student added"}), 201

@app.route("/api/predict", methods=["POST"])
def predict():
    d = request.json

    midterm = float(d.get("midterm", 0))
    attendance = float(d.get("attendance", 0))
    assignments = float(d.get("assignments", 0))
    study_hours = float(d.get("study_hours", 0))

    predicted = min(
        100,
        round(
            midterm * 0.40 +
            attendance * 0.25 +
            assignments * 0.15 +
            min(study_hours / 20 * 100, 100) * 0.20
        )
    )

    grade = "A+" if predicted >= 90 else \
            "A" if predicted >= 80 else \
            "B+" if predicted >= 70 else \
            "B" if predicted >= 60 else \
            "C" if predicted >= 50 else "F"

    return jsonify({
        "predicted_score": predicted,
        "grade": grade
    })

if __name__ == "__main__":

    with app.app_context():

        db.create_all()

        if Student.query.count() == 0:

            sample_student = Student(
                name="Lokesh",
                roll="101",
                student_class="Class 10A",
                score=85,
                attendance=92
            )

            db.session.add(sample_student)
            db.session.commit()

            print("Sample student added successfully!")

    app.run(debug=True)