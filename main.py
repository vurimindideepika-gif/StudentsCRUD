
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, field_validator
from datetime import date
import sqlite3

app = FastAPI(title="Students Database CRUD API")

from fastapi.responses import RedirectResponse

@app.get("/")
def home():
    return RedirectResponse(url="/docs")

DATABASE = "students.db"


# 1. Connect to the database and create the table
def create_table():
    with sqlite3.connect(DATABASE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                date_of_birth TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                course TEXT,
                address TEXT,
                enrollment_date TEXT
            )
        """)


create_table()


# 2. Define the student data we accept

class Student(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    date_of_birth: date
    email: str | None = None
    phone: str | None = None
    course: str | None = None
    address: str | None = None
    enrollment_date: date | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be empty")
        return value

# 3. CREATE: Add a new student
@app.post("/students", status_code=201)
def create_student(student: Student):
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.execute("""
            INSERT INTO students
            (name, date_of_birth, email, phone, course,
             address, enrollment_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            student.name,
            student.date_of_birth,
            student.email,
            student.phone,
            student.course,
            student.address,
            student.enrollment_date
        ))

        new_id = cursor.lastrowid

    return {
        "message": "Student created successfully",
        "student_id": new_id
    }


# 4. READ: List all students or filter by name
@app.get("/students")
def get_students(name: str | None = Query(default=None)):
    with sqlite3.connect(DATABASE) as conn:
        conn.row_factory = sqlite3.Row

        if name:
            rows = conn.execute("""
                SELECT * FROM students
                WHERE name LIKE ?
                ORDER BY student_id
            """, (f"%{name}%",)).fetchall()
        else:
            rows = conn.execute("""
                SELECT * FROM students
                ORDER BY student_id
            """).fetchall()
            
        print("\n========== ALL STUDENT DETAILS ==========")
        print("NUMBER OF STUDENTS:", len(rows))
        for row in rows:
            student = dict(row)

            print("----------------------------------------")
            print(f"Student ID      : {student['student_id']}")
            print(f"Name            : {student['name']}")
            print(f"Date of Birth   : {student['date_of_birth']}")
            print(f"Email           : {student['email']}")
            print(f"Phone           : {student['phone']}")
            print(f"Course          : {student['course']}")
            print(f"Address         : {student['address']}")
            print(f"Enrollment Date : {student['enrollment_date']}")

    print("========================================\n")

    return [dict(row) for row in rows]

# 5. READ: Get one student by ID
@app.get("/students/{student_id}")
def get_student(student_id: int):
    with sqlite3.connect(DATABASE) as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute("""
            SELECT * FROM students
            WHERE student_id = ?
        """, (student_id,)).fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Student not found")

    return dict(row)


# 6. UPDATE: Modify an existing student
@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.execute("""
            UPDATE students
            SET name = ?, date_of_birth = ?, email = ?,
                phone = ?, course = ?, address = ?,
                enrollment_date = ?
            WHERE student_id = ?
        """, (
            student.name,
            student.date_of_birth,
            student.email,
            student.phone,
            student.course,
            student.address,
            student.enrollment_date,
            student_id
        ))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404, detail="Student not found"
            )

    return {"message": "Student updated successfully"}


# 7. DELETE: Remove a student
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.execute("""
            DELETE FROM students WHERE student_id = ?
        """, (student_id,))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404, detail="Student not found"
            )

    return {"message": "Student deleted successfully"}
