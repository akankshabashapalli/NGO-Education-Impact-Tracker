
import pandas as pd
import random
from datetime import datetime, timedelta

# Make random data reproducible
random.seed(42)

# ==========================================
# 1. STUDENT DATASET
# ==========================================

students = []

locations = ["Nagole", "Uppal", "LB Nagar", "Dilsukhnagar"]
sample_times = [
    "09:30 AM",
    "10:00 AM",
    "11:30 AM",
    "02:00 PM",
    "04:00 PM"
]

for i in range(1, 101):

    student = {
        "student_id": f"STU{i:03d}",
        "age": random.randint(7, 14),
        "location": random.choice(locations),
        "enrolment_date": datetime(2026, 6, 1)
        + timedelta(days=random.randint(0, 30)),
          "enrolment_time": random.choice(sample_times)
    }

    students.append(student)

students_df = pd.DataFrame(students)

students_df.to_csv("data/students.csv", index=False)

print("Student dataset created successfully!")
print(students_df.head())


# ==========================================
# 2. ATTENDANCE DATASET
# ==========================================

attendance_records = []

# Generate 24 session dates
session_dates = [
    datetime(2026, 7, 1) + timedelta(days=i * 3)
    for i in range(24)
]

# Sample demonstration session times
sample_times = [
    "10:00 AM",
    "11:30 AM",
    "02:00 PM",
    "04:00 PM"
]

for student in students:

    for session_date in session_dates:

        demonstration_time = random.choice(sample_times)

        attendance = {
            "student_id": student["student_id"],
            "date": session_date,
            "demonstration_time": demonstration_time,
            "status": random.choices(
                ["Present", "Absent"],
                weights=[85, 15]
            )[0]
        }

        attendance_records.append(attendance)

attendance_df = pd.DataFrame(attendance_records)

attendance_df.to_csv("data/attendance.csv", index=False)

print("Attendance dataset created successfully!")
print(attendance_df.head())


# ==========================================
# 3. LEARNING ASSESSMENT DATASET
# ==========================================

assessment_records = []

for student in students:

    initial_score = random.randint(20, 60)

    final_score = min(
        100,
        initial_score + random.randint(5, 30)
    )

    assessment = {
        "student_id": student["student_id"],
        "initial_reading_score": initial_score,
        "final_reading_score": final_score
    }

    assessment_records.append(assessment)

assessment_df = pd.DataFrame(assessment_records)

assessment_df.to_csv("data/assessments.csv", index=False)

print("Learning assessment dataset created successfully!")
print(assessment_df.head())


# ==========================================
# 4. FINAL SUMMARY
# ==========================================

print("\nAll datasets created successfully!")

print("Total students:", len(students_df))
print("Total attendance records:", len(attendance_df))
print("Total assessment records:", len(assessment_df))
