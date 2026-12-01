import os
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "al_irshaad_secret_key")


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "school_management"),
    )


@app.route("/")
def dashboard():
    total_students = 0
    total_teachers = 0
    total_classes = 0
    total_subjects = 0
    db_status = "Disconnected"
    db_error = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        db_status = "Connected"

        for var_name, table_name in [
            ("total_students", "students"),
            ("total_teachers", "teachers"),
            ("total_classes", "classes"),
            ("total_subjects", "subjects"),
        ]:
            try:
                cursor.execute(f"SELECT COUNT(*) AS cnt FROM {table_name}")
                row = cursor.fetchone()
                val = (row["cnt"] if isinstance(row, dict) else row[0]) if row else 0
                if var_name == "total_students":
                    total_students = val
                elif var_name == "total_teachers":
                    total_teachers = val
                elif var_name == "total_classes":
                    total_classes = val
                elif var_name == "total_subjects":
                    total_subjects = val
            except Exception as table_err:
                if not db_error:
                    db_error = f"Table '{table_name}' count error: {table_err}"

        cursor.close()
        conn.close()
    except Exception as conn_err:
        db_status = "Disconnected"
        db_error = str(conn_err)

    return render_template(
        "dashboard.html",
        total_students=total_students,
        total_teachers=total_teachers,
        total_classes=total_classes,
        total_subjects=total_subjects,
        db_status=db_status,
        db_error=db_error,
    )

@app.route("/students")
def students():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students ORDER BY student_id DESC")
    student_list = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("students.html", students=student_list)


@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        student_id = request.form.get("student_id") or None
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        gender = request.form.get("gender") or None
        date_of_birth = request.form.get("date_of_birth") or None
        phone = request.form.get("phone") or None
        address = request.form.get("address") or None
        admission_date = request.form.get("admission_date") or None

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            if student_id:
                cursor.execute(
                    """
                    INSERT INTO students
                    (student_id, first_name, last_name, gender, date_of_birth, phone, address, admission_date)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        student_id,
                        first_name,
                        last_name,
                        gender,
                        date_of_birth,
                        phone,
                        address,
                        admission_date,
                    ),
                )
            else:
                cursor.execute(
                    """
                    INSERT INTO students
                    (first_name, last_name, gender, date_of_birth, phone, address, admission_date)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        first_name,
                        last_name,
                        gender,
                        date_of_birth,
                        phone,
                        address,
                        admission_date,
                    ),
                )

            conn.commit()
            cursor.close()
            conn.close()

            flash("Student registered successfully!", "success")
            return redirect(url_for("students"))
        except Exception as e:
            flash(f"Could not register student: {e}", "error")

    return render_template("add_students.html")


@app.route("/edit_student/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        gender = request.form.get("gender") or None
        date_of_birth = request.form.get("date_of_birth") or None
        phone = request.form.get("phone") or None
        address = request.form.get("address") or None
        admission_date = request.form.get("admission_date") or None

        cursor.execute(
            """
            UPDATE students
            SET first_name=%s, last_name=%s, gender=%s, date_of_birth=%s,
                phone=%s, address=%s, admission_date=%s
            WHERE student_id=%s
            """,
            (
                first_name,
                last_name,
                gender,
                date_of_birth,
                phone,
                address,
                admission_date,
                student_id,
            ),
        )
        conn.commit()
        cursor.close()
        conn.close()

        flash("Student updated successfully!", "success")
        return redirect(url_for("students"))

    cursor.execute("SELECT * FROM students WHERE student_id = %s", (student_id,))
    student = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template("edit_students.html", student=student)


@app.route("/delete_student/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))
    conn.commit()
    cursor.close()
    conn.close()

    flash("Student deleted successfully!", "success")
    return redirect(url_for("students"))


@app.route("/teachers")
def teachers():
    teacher_list = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM teachers ORDER BY teacher_id DESC")
        teacher_list = cursor.fetchall()
        cursor.close()
        conn.close()
    except Exception as e:
        flash(f"Could not load teachers: {e}", "error")

    return render_template("teachers.html", teachers=teacher_list)


@app.route("/add_teacher", methods=["GET", "POST"])
def add_teacher():
    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        gender = request.form.get("gender") or None
        phone = request.form.get("phone") or None
        email = request.form.get("email") or None
        subject_specialty = request.form.get("subject_specialty") or None
        hire_date = request.form.get("hire_date") or None

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO teachers
            (first_name, last_name, gender, phone, email, subject_specialty, hire_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (first_name, last_name, gender, phone, email, subject_specialty, hire_date),
        )
        conn.commit()
        cursor.close()
        conn.close()

        flash("Teacher added successfully!", "success")
        return redirect(url_for("teachers"))

    return render_template("add_teacher.html")


@app.route("/edit_teacher/<int:teacher_id>", methods=["GET", "POST"])
def edit_teacher(teacher_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        gender = request.form.get("gender") or None
        phone = request.form.get("phone") or None
        email = request.form.get("email") or None
        subject_specialty = request.form.get("subject_specialty") or None
        hire_date = request.form.get("hire_date") or None

        cursor.execute(
            """
            UPDATE teachers
            SET first_name=%s, last_name=%s, gender=%s, phone=%s,
                email=%s, subject_specialty=%s, hire_date=%s
            WHERE teacher_id=%s
            """,
            (
                first_name,
                last_name,
                gender,
                phone,
                email,
                subject_specialty,
                hire_date,
                teacher_id,
            ),
        )
        conn.commit()
        cursor.close()
        conn.close()

        flash("Teacher updated successfully!", "success")
        return redirect(url_for("teachers"))

    cursor.execute("SELECT * FROM teachers WHERE teacher_id = %s", (teacher_id,))
    teacher = cursor.fetchone()
    cursor.close()
    conn.close()

    if not teacher:
        flash("Teacher not found.", "error")
        return redirect(url_for("teachers"))

    return render_template("edit_teacher.html", teacher=teacher)


@app.route("/delete_teacher/<int:teacher_id>", methods=["POST"])
def delete_teacher(teacher_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM teachers WHERE teacher_id = %s", (teacher_id,))
    conn.commit()
    cursor.close()
    conn.close()

    flash("Teacher deleted successfully!", "success")
    return redirect(url_for("teachers"))


@app.route("/classes")
def classes():
    class_list = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT c.*, t.first_name, t.last_name
            FROM classes c
            LEFT JOIN teachers t ON c.teacher_id = t.teacher_id
            ORDER BY c.class_id DESC
            """
        )
        class_list = cursor.fetchall()
        cursor.close()
        conn.close()
    except Exception as e:
        flash(f"Could not load classes: {e}", "error")

    return render_template("classes.html", classes=class_list)


@app.route("/add_class", methods=["GET", "POST"])
def add_class():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT teacher_id, first_name, last_name FROM teachers ORDER BY first_name, last_name")
    teacher_list = cursor.fetchall()

    if request.method == "POST":
        class_name = request.form.get("class_name", "").strip()
        section = request.form.get("section") or None
        teacher_id = request.form.get("teacher_id") or None
        room_number = request.form.get("room_number") or None
        capacity = request.form.get("capacity") or 40

        try:
            cursor.execute(
                """
                INSERT INTO classes (class_name, section, teacher_id, room_number, capacity)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (class_name, section, teacher_id, room_number, capacity),
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Class added successfully!", "success")
            return redirect(url_for("classes"))
        except Exception as e:
            flash(f"Could not add class: {e}", "error")

    cursor.close()
    conn.close()
    return render_template("add_class.html", teachers=teacher_list)


@app.route("/edit_class/<int:class_id>", methods=["GET", "POST"])
def edit_class(class_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        class_name = request.form.get("class_name", "").strip()
        section = request.form.get("section") or None
        teacher_id = request.form.get("teacher_id") or None
        room_number = request.form.get("room_number") or None
        capacity = request.form.get("capacity") or 40

        try:
            cursor.execute(
                """
                UPDATE classes
                SET class_name=%s, section=%s, teacher_id=%s, room_number=%s, capacity=%s
                WHERE class_id=%s
                """,
                (class_name, section, teacher_id, room_number, capacity, class_id),
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Class updated successfully!", "success")
            return redirect(url_for("classes"))
        except Exception as e:
            flash(f"Could not update class: {e}", "error")

    cursor.execute("SELECT * FROM classes WHERE class_id = %s", (class_id,))
    class_item = cursor.fetchone()
    cursor.execute("SELECT teacher_id, first_name, last_name FROM teachers ORDER BY first_name, last_name")
    teacher_list = cursor.fetchall()
    cursor.close()
    conn.close()

    if not class_item:
        flash("Class not found.", "error")
        return redirect(url_for("classes"))

    return render_template("edit_class.html", class_item=class_item, teachers=teacher_list)


@app.route("/delete_class/<int:class_id>", methods=["POST"])
def delete_class(class_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM classes WHERE class_id = %s", (class_id,))
    conn.commit()
    cursor.close()
    conn.close()

    flash("Class deleted successfully!", "success")
    return redirect(url_for("classes"))


@app.route("/subjects")
def subjects():
    subject_list = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT s.*, c.class_name, c.section, t.first_name, t.last_name
            FROM subjects s
            LEFT JOIN classes c ON s.class_id = c.class_id
            LEFT JOIN teachers t ON s.teacher_id = t.teacher_id
            ORDER BY s.subject_id DESC
            """
        )
        subject_list = cursor.fetchall()
        cursor.close()
        conn.close()
    except Exception as e:
        flash(f"Could not load subjects: {e}", "error")

    return render_template("subjects.html", subjects=subject_list)


@app.route("/add_subject", methods=["GET", "POST"])
def add_subject():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT class_id, class_name, section FROM classes ORDER BY class_name, section")
    class_list = cursor.fetchall()
    cursor.execute("SELECT teacher_id, first_name, last_name FROM teachers ORDER BY first_name, last_name")
    teacher_list = cursor.fetchall()

    if request.method == "POST":
        subject_name = request.form.get("subject_name", "").strip()
        subject_code = request.form.get("subject_code") or None
        class_id = request.form.get("class_id") or None
        teacher_id = request.form.get("teacher_id") or None

        try:
            cursor.execute(
                """
                INSERT INTO subjects (subject_name, subject_code, class_id, teacher_id)
                VALUES (%s, %s, %s, %s)
                """,
                (subject_name, subject_code, class_id, teacher_id),
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Subject added successfully!", "success")
            return redirect(url_for("subjects"))
        except Exception as e:
            flash(f"Could not add subject: {e}", "error")

    cursor.close()
    conn.close()
    return render_template("add_subject.html", classes=class_list, teachers=teacher_list)


@app.route("/edit_subject/<int:subject_id>", methods=["GET", "POST"])
def edit_subject(subject_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        subject_name = request.form.get("subject_name", "").strip()
        subject_code = request.form.get("subject_code") or None
        class_id = request.form.get("class_id") or None
        teacher_id = request.form.get("teacher_id") or None

        try:
            cursor.execute(
                """
                UPDATE subjects
                SET subject_name=%s, subject_code=%s, class_id=%s, teacher_id=%s
                WHERE subject_id=%s
                """,
                (subject_name, subject_code, class_id, teacher_id, subject_id),
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Subject updated successfully!", "success")
            return redirect(url_for("subjects"))
        except Exception as e:
            flash(f"Could not update subject: {e}", "error")

    cursor.execute("SELECT * FROM subjects WHERE subject_id = %s", (subject_id,))
    subject = cursor.fetchone()
    cursor.execute("SELECT class_id, class_name, section FROM classes ORDER BY class_name, section")
    class_list = cursor.fetchall()
    cursor.execute("SELECT teacher_id, first_name, last_name FROM teachers ORDER BY first_name, last_name")
    teacher_list = cursor.fetchall()
    cursor.close()
    conn.close()

    if not subject:
        flash("Subject not found.", "error")
        return redirect(url_for("subjects"))

    return render_template(
        "edit_subject.html",
        subject=subject,
        classes=class_list,
        teachers=teacher_list,
    )


@app.route("/delete_subject/<int:subject_id>", methods=["POST"])
def delete_subject(subject_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM subjects WHERE subject_id = %s", (subject_id,))
    conn.commit()
    cursor.close()
    conn.close()

    flash("Subject deleted successfully!", "success")
    return redirect(url_for("subjects"))


from datetime import date



@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT class_id, class_name, section FROM classes ORDER BY class_name, section")
    class_list = cursor.fetchall()

    cursor.execute("SELECT subject_id, subject_name, subject_code FROM subjects ORDER BY subject_name")
    subject_list = cursor.fetchall()

    cursor.execute("SELECT student_id, first_name, last_name FROM students ORDER BY first_name, last_name")
    student_list = cursor.fetchall()

    selected_class_id = request.values.get("class_id") or (str(class_list[0]["class_id"]) if class_list else "")
    selected_subject_id = request.values.get("subject_id") or ""
    selected_date = request.values.get("attendance_date") or date.today().isoformat()

    if request.method == "POST":
        class_id = request.form.get("class_id") or None
        subject_id = request.form.get("subject_id") or None
        attendance_date = request.form.get("attendance_date") or date.today().isoformat()

        if not class_id:
            flash("Please select a class before saving attendance.", "error")
        elif not student_list:
            flash("No students found to mark attendance for.", "error")
        else:
            try:
                for student in student_list:
                    sid = student["student_id"]
                    status = request.form.get(f"status_{sid}") or "Present"
                    remarks = (request.form.get(f"remarks_{sid}") or "").strip() or None

                    cursor.execute(
                        """
                        INSERT INTO attendance (student_id, class_id, subject_id, attendance_date, status, remarks)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON DUPLICATE KEY UPDATE
                            status = VALUES(status),
                            remarks = VALUES(remarks)
                        """,
                        (sid, class_id, subject_id, attendance_date, status, remarks),
                    )

                conn.commit()
                flash("Attendance saved successfully!", "success")
                cursor.close()
                conn.close()
                return redirect(
                    url_for(
                        "attendance",
                        class_id=class_id,
                        subject_id=subject_id or "",
                        attendance_date=attendance_date,
                    )
                )
            except Exception as e:
                flash(f"Could not save attendance: {e}", "error")

    records = []
    existing_map = {}
    try:
        query = """
            SELECT a.*,
                   s.first_name AS student_first,
                   s.last_name AS student_last,
                   c.class_name,
                   c.section,
                   sub.subject_name
            FROM attendance a
            JOIN students s ON a.student_id = s.student_id
            JOIN classes c ON a.class_id = c.class_id
            LEFT JOIN subjects sub ON a.subject_id = sub.subject_id
            WHERE 1=1
        """
        params = []

        if selected_class_id:
            query += " AND a.class_id = %s"
            params.append(selected_class_id)
        if selected_subject_id:
            query += " AND a.subject_id = %s"
            params.append(selected_subject_id)
        if selected_date:
            query += " AND a.attendance_date = %s"
            params.append(selected_date)

        query += " ORDER BY s.first_name, s.last_name"
        cursor.execute(query, params)
        records = cursor.fetchall()

        for row in records:
            existing_map[row["student_id"]] = row
    except Exception as e:
        flash(f"Could not load attendance records: {e}", "error")

    cursor.close()
    conn.close()

    return render_template(
        "attendance.html",
        classes=class_list,
        subjects=subject_list,
        students=student_list,
        records=records,
        existing_map=existing_map,
        selected_class_id=str(selected_class_id),
        selected_subject_id=str(selected_subject_id),
        selected_date=selected_date,
    )



@app.route("/fees")
def fees():
    fee_list = []
    total_due = 0
    total_paid = 0
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT f.*, s.first_name, s.last_name
            FROM fees f
            JOIN students s ON f.student_id = s.student_id
            ORDER BY f.fee_id DESC
            """
        )
        fee_list = cursor.fetchall()

        for item in fee_list:
            total_due += float(item["amount_due"] or 0)
            total_paid += float(item["amount_paid"] or 0)

        cursor.close()
        conn.close()
    except Exception as e:
        flash(f"Could not load fees: {e}", "error")

    total_balance = total_due - total_paid
    return render_template(
        "fees.html",
        fees=fee_list,
        total_due=total_due,
        total_paid=total_paid,
        total_balance=total_balance,
    )


@app.route("/add_fee", methods=["GET", "POST"])
def add_fee():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT student_id, first_name, last_name FROM students ORDER BY first_name, last_name")
    student_list = cursor.fetchall()

    if request.method == "POST":
        student_id = request.form.get("student_id")
        fee_type = request.form.get("fee_type", "").strip()
        amount_due = float(request.form.get("amount_due") or 0)
        amount_paid = float(request.form.get("amount_paid") or 0)
        payment_date = request.form.get("payment_date") or None
        payment_method = request.form.get("payment_method") or None
        remarks = (request.form.get("remarks") or "").strip() or None

        if amount_paid >= amount_due and amount_due > 0:
            status = "Paid"
        elif amount_paid > 0:
            status = "Partial"
        else:
            status = "Unpaid"

        try:
            cursor.execute(
                """
                INSERT INTO fees
                (student_id, fee_type, amount_due, amount_paid, payment_date, payment_method, status, remarks)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    student_id,
                    fee_type,
                    amount_due,
                    amount_paid,
                    payment_date,
                    payment_method,
                    status,
                    remarks,
                ),
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Fee record added successfully!", "success")
            return redirect(url_for("fees"))
        except Exception as e:
            flash(f"Could not add fee record: {e}", "error")

    cursor.close()
    conn.close()
    return render_template("add_fee.html", students=student_list)


@app.route("/edit_fee/<int:fee_id>", methods=["GET", "POST"])
def edit_fee(fee_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        student_id = request.form.get("student_id")
        fee_type = request.form.get("fee_type", "").strip()
        amount_due = float(request.form.get("amount_due") or 0)
        amount_paid = float(request.form.get("amount_paid") or 0)
        payment_date = request.form.get("payment_date") or None
        payment_method = request.form.get("payment_method") or None
        remarks = (request.form.get("remarks") or "").strip() or None

        if amount_paid >= amount_due and amount_due > 0:
            status = "Paid"
        elif amount_paid > 0:
            status = "Partial"
        else:
            status = "Unpaid"

        try:
            cursor.execute(
                """
                UPDATE fees
                SET student_id=%s, fee_type=%s, amount_due=%s, amount_paid=%s,
                    payment_date=%s, payment_method=%s, status=%s, remarks=%s
                WHERE fee_id=%s
                """,
                (
                    student_id,
                    fee_type,
                    amount_due,
                    amount_paid,
                    payment_date,
                    payment_method,
                    status,
                    remarks,
                    fee_id,
                ),
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Fee record updated successfully!", "success")
            return redirect(url_for("fees"))
        except Exception as e:
            flash(f"Could not update fee record: {e}", "error")

    cursor.execute("SELECT * FROM fees WHERE fee_id = %s", (fee_id,))
    fee = cursor.fetchone()
    cursor.execute("SELECT student_id, first_name, last_name FROM students ORDER BY first_name, last_name")
    student_list = cursor.fetchall()
    cursor.close()
    conn.close()

    if not fee:
        flash("Fee record not found.", "error")
        return redirect(url_for("fees"))

    return render_template("edit_fee.html", fee=fee, students=student_list)


@app.route("/delete_fee/<int:fee_id>", methods=["POST"])
def delete_fee(fee_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM fees WHERE fee_id = %s", (fee_id,))
    conn.commit()
    cursor.close()
    conn.close()

    flash("Fee record deleted successfully!", "success")
    return redirect(url_for("fees"))




def calculate_grade(percentage):
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 50:
        return "D"
    return "F"


@app.route("/exams")
def exams():
    exam_list = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT e.*,
                   c.class_name,
                   c.section,
                   sub.subject_name,
                   sub.subject_code
            FROM exams e
            LEFT JOIN classes c ON e.class_id = c.class_id
            LEFT JOIN subjects sub ON e.subject_id = sub.subject_id
            ORDER BY e.exam_id DESC
            """
        )
        exam_list = cursor.fetchall()
        cursor.close()
        conn.close()
    except Exception as e:
        flash(f"Could not load exams: {e}", "error")

    return render_template("exams.html", exams=exam_list)


@app.route("/add_exam", methods=["GET", "POST"])
def add_exam():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT class_id, class_name, section FROM classes ORDER BY class_name, section")
    class_list = cursor.fetchall()
    cursor.execute("SELECT subject_id, subject_name, subject_code FROM subjects ORDER BY subject_name")
    subject_list = cursor.fetchall()

    if request.method == "POST":
        exam_name = request.form.get("exam_name", "").strip()
        exam_date = request.form.get("exam_date") or None
        class_id = request.form.get("class_id") or None
        subject_id = request.form.get("subject_id") or None
        max_marks = float(request.form.get("max_marks") or 100)
        remarks = (request.form.get("remarks") or "").strip() or None

        try:
            cursor.execute(
                """
                INSERT INTO exams (exam_name, exam_date, class_id, subject_id, max_marks, remarks)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (exam_name, exam_date, class_id, subject_id, max_marks, remarks),
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Exam created successfully!", "success")
            return redirect(url_for("exams"))
        except Exception as e:
            flash(f"Could not create exam: {e}", "error")

    cursor.close()
    conn.close()
    return render_template("add_exam.html", classes=class_list, subjects=subject_list)


@app.route("/exam/<int:exam_id>/scores", methods=["GET", "POST"])
def exam_scores(exam_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT e.*, c.class_name, c.section, sub.subject_name
        FROM exams e
        LEFT JOIN classes c ON e.class_id = c.class_id
        LEFT JOIN subjects sub ON e.subject_id = sub.subject_id
        WHERE e.exam_id = %s
        """,
        (exam_id,),
    )
    exam = cursor.fetchone()

    if not exam:
        cursor.close()
        conn.close()
        flash("Exam not found.", "error")
        return redirect(url_for("exams"))

    cursor.execute("SELECT student_id, first_name, last_name FROM students ORDER BY first_name, last_name")
    student_list = cursor.fetchall()
    max_marks = float(exam["max_marks"] or 100)

    if request.method == "POST":
        try:
            for st in student_list:
                sid = st["student_id"]
                raw_marks = request.form.get(f"marks_{sid}")
                if raw_marks is None or raw_marks.strip() == "":
                    continue

                marks_val = float(raw_marks)
                percentage = (marks_val / max_marks * 100) if max_marks > 0 else 0
                grade = calculate_grade(percentage)
                remarks = (request.form.get(f"remarks_{sid}") or "").strip() or None

                cursor.execute(
                    """
                    INSERT INTO exam_results (exam_id, student_id, marks_obtained, grade, remarks)
                    VALUES (%s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        marks_obtained = VALUES(marks_obtained),
                        grade = VALUES(grade),
                        remarks = VALUES(remarks)
                    """,
                    (exam_id, sid, marks_val, grade, remarks),
                )

            conn.commit()
            cursor.close()
            conn.close()
            flash("Exam scores saved!", "success")
            return redirect(url_for("exam_scores", exam_id=exam_id))
        except Exception as e:
            flash(f"Could not save scores: {e}", "error")

    cursor.execute("SELECT * FROM exam_results WHERE exam_id = %s", (exam_id,))
    existing_rows = cursor.fetchall()
    results_map = {row["student_id"]: row for row in existing_rows}

    cursor.close()
    conn.close()
    return render_template(
        "exam_scores.html",
        exam=exam,
        students=student_list,
        results_map=results_map,
    )


@app.route("/delete_exam/<int:exam_id>", methods=["POST"])
def delete_exam(exam_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM exams WHERE exam_id = %s", (exam_id,))
    conn.commit()
    cursor.close()
    conn.close()

    flash("Exam deleted successfully!", "success")
    return redirect(url_for("exams"))



@app.route("/reports")
def reports():
    report_type = request.args.get("type", "overview")
    attendance_rows = []
    fee_rows = []
    exam_rows = []
    fee_summary = {"total_due": 0.0, "total_paid": 0.0, "total_balance": 0.0}

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Attendance summary per student
        try:
            cursor.execute(
                """
                SELECT s.student_id,
                       s.first_name,
                       s.last_name,
                       COUNT(a.attendance_id) AS total_days,
                       SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS present_count,
                       SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END) AS absent_count,
                       SUM(CASE WHEN a.status = 'Late' THEN 1 ELSE 0 END) AS late_count,
                       SUM(CASE WHEN a.status = 'Excused' THEN 1 ELSE 0 END) AS excused_count
                FROM students s
                LEFT JOIN attendance a ON s.student_id = a.student_id
                GROUP BY s.student_id, s.first_name, s.last_name
                ORDER BY s.first_name, s.last_name
                """
            )
            attendance_rows = cursor.fetchall()
        except Exception:
            attendance_rows = []

        # Fee summary per student
        try:
            cursor.execute(
                """
                SELECT s.student_id,
                       s.first_name,
                       s.last_name,
                       COALESCE(SUM(f.amount_due), 0) AS total_due,
                       COALESCE(SUM(f.amount_paid), 0) AS total_paid
                FROM students s
                LEFT JOIN fees f ON s.student_id = f.student_id
                GROUP BY s.student_id, s.first_name, s.last_name
                ORDER BY s.first_name, s.last_name
                """
            )
            fee_rows = cursor.fetchall()
            for row in fee_rows:
                due_val = float(row["total_due"] or 0)
                paid_val = float(row["total_paid"] or 0)
                row["balance"] = due_val - paid_val
                fee_summary["total_due"] += due_val
                fee_summary["total_paid"] += paid_val
            fee_summary["total_balance"] = fee_summary["total_due"] - fee_summary["total_paid"]
        except Exception:
            fee_rows = []

        # Exam results summary
        try:
            cursor.execute(
                """
                SELECT er.result_id,
                       e.exam_name,
                       e.max_marks,
                       sub.subject_name,
                       s.first_name,
                       s.last_name,
                       er.marks_obtained,
                       er.grade
                FROM exam_results er
                JOIN exams e ON er.exam_id = e.exam_id
                JOIN students s ON er.student_id = s.student_id
                LEFT JOIN subjects sub ON e.subject_id = sub.subject_id
                ORDER BY e.exam_id DESC, s.first_name, s.last_name
                """
            )
            exam_rows = cursor.fetchall()
        except Exception:
            exam_rows = []

        cursor.close()
        conn.close()
    except Exception as e:
        flash(f"Could not generate reports: {e}", "error")

    return render_template(
        "reports.html",
        report_type=report_type,
        attendance_rows=attendance_rows,
        fee_rows=fee_rows,
        fee_summary=fee_summary,
        exam_rows=exam_rows,
    )



import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "school_management")
DB_PORT = int(os.getenv("DB_PORT", "3306"))





if __name__ == "__main__":
    app.run(debug=True)