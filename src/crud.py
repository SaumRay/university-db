# =============================================================
#  crud.py
#  Full CRUD operations for every table in university_db.
#
#  Pattern used throughout:
#    - get_connection() / get_cursor() from config.py
#    - Parameterized queries only — zero string formatting
#    - Every function opens+closes its own connection so
#      callers don't have to manage connections manually
#    - Returns plain dicts (or lists of dicts) for easy display
# =============================================================

from config import get_connection, get_cursor


# =============================================================
#  UTILITY
# =============================================================

def _fetchall(sql: str, params: tuple = ()) -> list[dict]:
    """Run a SELECT and return all rows as a list of dicts."""
    conn = get_connection()
    cur  = get_cursor(conn)
    cur.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def _fetchone(sql: str, params: tuple = ()) -> dict | None:
    """Run a SELECT and return one row as a dict (or None)."""
    conn = get_connection()
    cur  = get_cursor(conn)
    cur.execute(sql, params)
    row  = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def _execute(sql: str, params: tuple = ()) -> int:
    """
    Run an INSERT / UPDATE / DELETE.
    Returns rowcount (number of rows affected).
    """
    conn = get_connection()
    cur  = get_cursor(conn)
    cur.execute(sql, params)
    affected = cur.rowcount
    conn.commit()
    conn.close()
    return affected


def _insert_returning(sql: str, params: tuple = ()) -> dict:
    """Run an INSERT … RETURNING * and return the new row."""
    conn = get_connection()
    cur  = get_cursor(conn)
    cur.execute(sql, params)
    row  = cur.fetchone()
    conn.commit()
    conn.close()
    return dict(row)


# =============================================================
#  1. DEPARTMENTS
# =============================================================

def create_department(name: str, code: str, established_on: str) -> dict:
    """
    Insert a new department.
    established_on format: 'YYYY-MM-DD'
    Returns the newly created row.
    """
    sql = """
        INSERT INTO departments (name, code, established_on)
        VALUES (%s, %s, %s)
        RETURNING *
    """
    return _insert_returning(sql, (name, code, established_on))


def get_department(department_id: int) -> dict | None:
    """Fetch one department by its primary key."""
    return _fetchone(
        "SELECT * FROM departments WHERE department_id = %s",
        (department_id,)
    )


def get_all_departments() -> list[dict]:
    """Return all departments ordered by name."""
    return _fetchall("SELECT * FROM departments ORDER BY name")


def update_department(department_id: int, **fields) -> int:
    """
    Update any combination of department fields.
    Usage:  update_department(1, name="CS & AI", code="CSAI")
    Returns number of rows updated (0 = not found, 1 = success).
    """
    allowed = {"name", "code", "established_on"}
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        return 0
    set_clause = ", ".join(f"{k} = %s" for k in updates)
    sql = f"UPDATE departments SET {set_clause} WHERE department_id = %s"
    return _execute(sql, (*updates.values(), department_id))


def delete_department(department_id: int) -> int:
    """
    Delete a department.
    Will raise an error if students/professors still reference it
    (enforced by ON DELETE RESTRICT in schema).
    """
    return _execute(
        "DELETE FROM departments WHERE department_id = %s",
        (department_id,)
    )


# =============================================================
#  2. STUDENTS
# =============================================================

def create_student(
    first_name: str, last_name: str, email: str,
    date_of_birth: str, department_id: int,
    phone: str = None, enrollment_date: str = None, gpa: float = 0.0
) -> dict:
    """
    Insert a new student.
    enrollment_date defaults to today if not provided.
    """
    sql = """
        INSERT INTO students
            (first_name, last_name, email, phone,
             date_of_birth, enrollment_date, gpa, department_id)
        VALUES (%s, %s, %s, %s, %s,
                COALESCE(%s, CURRENT_DATE), %s, %s)
        RETURNING *
    """
    return _insert_returning(sql, (
        first_name, last_name, email, phone,
        date_of_birth, enrollment_date, gpa, department_id
    ))


def get_student(student_id: int) -> dict | None:
    """Fetch one student with their department name."""
    sql = """
        SELECT s.*, d.name AS department_name, d.code AS department_code
        FROM   students    s
        JOIN   departments d ON d.department_id = s.department_id
        WHERE  s.student_id = %s
    """
    return _fetchone(sql, (student_id,))


def get_all_students(department_id: int = None) -> list[dict]:
    """
    Return all students, optionally filtered by department.
    Includes department name for display convenience.
    """
    sql = """
        SELECT s.*, d.name AS department_name, d.code AS department_code
        FROM   students    s
        JOIN   departments d ON d.department_id = s.department_id
        {where}
        ORDER BY s.last_name, s.first_name
    """
    if department_id:
        return _fetchall(
            sql.format(where="WHERE s.department_id = %s"),
            (department_id,)
        )
    return _fetchall(sql.format(where=""))


def update_student(student_id: int, **fields) -> int:
    """
    Update any student fields.
    Usage:  update_student(1, email="new@uni.edu", gpa=9.0)
    """
    allowed = {"first_name", "last_name", "email", "phone",
               "date_of_birth", "enrollment_date", "gpa", "department_id"}
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        return 0
    set_clause = ", ".join(f"{k} = %s" for k in updates)
    sql = f"UPDATE students SET {set_clause} WHERE student_id = %s"
    return _execute(sql, (*updates.values(), student_id))


def delete_student(student_id: int) -> int:
    """
    Delete a student.
    Their enrollments are cascade-deleted automatically
    (ON DELETE CASCADE on enrollments table).
    """
    return _execute(
        "DELETE FROM students WHERE student_id = %s",
        (student_id,)
    )


def search_students(query: str) -> list[dict]:
    """
    Full-text style search across first name, last name, email.
    Usage: search_students("aarav")
    """
    like = f"%{query.lower()}%"
    sql = """
        SELECT s.*, d.name AS department_name
        FROM   students    s
        JOIN   departments d ON d.department_id = s.department_id
        WHERE  LOWER(s.first_name) LIKE %s
            OR LOWER(s.last_name)  LIKE %s
            OR LOWER(s.email)      LIKE %s
        ORDER BY s.last_name
    """
    return _fetchall(sql, (like, like, like))


# =============================================================
#  3. PROFESSORS
# =============================================================

def create_professor(
    first_name: str, last_name: str, email: str,
    department_id: int, hire_date: str = None,
    phone: str = None, designation: str = "Assistant Professor"
) -> dict:
    sql = """
        INSERT INTO professors
            (first_name, last_name, email, phone,
             hire_date, designation, department_id)
        VALUES (%s, %s, %s, %s,
                COALESCE(%s, CURRENT_DATE), %s, %s)
        RETURNING *
    """
    return _insert_returning(sql, (
        first_name, last_name, email, phone,
        hire_date, designation, department_id
    ))


def get_professor(professor_id: int) -> dict | None:
    """Fetch one professor with department name."""
    sql = """
        SELECT p.*, d.name AS department_name, d.code AS department_code
        FROM   professors  p
        JOIN   departments d ON d.department_id = p.department_id
        WHERE  p.professor_id = %s
    """
    return _fetchone(sql, (professor_id,))


def get_all_professors(department_id: int = None) -> list[dict]:
    """Return all professors, optionally filtered by department."""
    sql = """
        SELECT p.*, d.name AS department_name, d.code AS department_code
        FROM   professors  p
        JOIN   departments d ON d.department_id = p.department_id
        {where}
        ORDER BY p.last_name
    """
    if department_id:
        return _fetchall(
            sql.format(where="WHERE p.department_id = %s"),
            (department_id,)
        )
    return _fetchall(sql.format(where=""))


def update_professor(professor_id: int, **fields) -> int:
    allowed = {"first_name", "last_name", "email", "phone",
               "hire_date", "designation", "department_id"}
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        return 0
    set_clause = ", ".join(f"{k} = %s" for k in updates)
    sql = f"UPDATE professors SET {set_clause} WHERE professor_id = %s"
    return _execute(sql, (*updates.values(), professor_id))


def delete_professor(professor_id: int) -> int:
    """
    Delete a professor.
    Their courses will have professor_id set to NULL
    (ON DELETE SET NULL on courses table).
    """
    return _execute(
        "DELETE FROM professors WHERE professor_id = %s",
        (professor_id,)
    )


# =============================================================
#  4. COURSES
# =============================================================

def create_course(
    title: str, code: str, credits: int,
    semester: str, department_id: int,
    max_seats: int = 60, professor_id: int = None
) -> dict:
    sql = """
        INSERT INTO courses
            (title, code, credits, max_seats,
             semester, department_id, professor_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING *
    """
    return _insert_returning(sql, (
        title, code, credits, max_seats,
        semester, department_id, professor_id
    ))


def get_course(course_id: int) -> dict | None:
    """Fetch one course with department + professor names."""
    sql = """
        SELECT c.*,
               d.name                             AS department_name,
               p.first_name || ' ' || p.last_name AS professor_name,
               COUNT(e.enrollment_id)             AS enrolled_count
        FROM   courses     c
        JOIN   departments d  ON d.department_id  = c.department_id
        LEFT JOIN professors p ON p.professor_id  = c.professor_id
        LEFT JOIN enrollments e ON e.course_id    = c.course_id
        WHERE  c.course_id = %s
        GROUP BY c.course_id, d.name, p.first_name, p.last_name
    """
    return _fetchone(sql, (course_id,))


def get_all_courses(department_id: int = None) -> list[dict]:
    """Return all courses with enrollment counts."""
    sql = """
        SELECT c.*,
               d.name                             AS department_name,
               p.first_name || ' ' || p.last_name AS professor_name,
               COUNT(e.enrollment_id)             AS enrolled_count
        FROM   courses       c
        JOIN   departments   d  ON d.department_id = c.department_id
        LEFT JOIN professors p  ON p.professor_id  = c.professor_id
        LEFT JOIN enrollments e ON e.course_id     = c.course_id
        {where}
        GROUP BY c.course_id, d.name, p.first_name, p.last_name
        ORDER BY c.code
    """
    if department_id:
        return _fetchall(
            sql.format(where="WHERE c.department_id = %s"),
            (department_id,)
        )
    return _fetchall(sql.format(where=""))


def update_course(course_id: int, **fields) -> int:
    allowed = {"title", "code", "credits", "max_seats",
               "semester", "department_id", "professor_id"}
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        return 0
    set_clause = ", ".join(f"{k} = %s" for k in updates)
    sql = f"UPDATE courses SET {set_clause} WHERE course_id = %s"
    return _execute(sql, (*updates.values(), course_id))


def delete_course(course_id: int) -> int:
    """
    Delete a course.
    All enrollments for this course are cascade-deleted.
    """
    return _execute(
        "DELETE FROM courses WHERE course_id = %s",
        (course_id,)
    )


# =============================================================
#  5. ENROLLMENTS
# =============================================================

def enroll_student(
    student_id: int, course_id: int,
    enrolled_on: str = None, grade: float = None,
    status: str = "active"
) -> dict:
    """
    Enroll a student in a course.
    Raises an error if the student is already enrolled
    (enforced by UNIQUE constraint in schema).
    """
    sql = """
        INSERT INTO enrollments
            (student_id, course_id, enrolled_on, grade, status)
        VALUES (%s, %s, COALESCE(%s, CURRENT_DATE), %s, %s)
        RETURNING *
    """
    return _insert_returning(sql, (
        student_id, course_id, enrolled_on, grade, status
    ))


def get_enrollment(enrollment_id: int) -> dict | None:
    """Fetch one enrollment with student + course names."""
    sql = """
        SELECT e.*,
               s.first_name || ' ' || s.last_name AS student_name,
               c.title                             AS course_title,
               c.code                              AS course_code
        FROM   enrollments e
        JOIN   students    s ON s.student_id = e.student_id
        JOIN   courses     c ON c.course_id  = e.course_id
        WHERE  e.enrollment_id = %s
    """
    return _fetchone(sql, (enrollment_id,))


def get_student_enrollments(student_id: int) -> list[dict]:
    """Return all courses a student is enrolled in."""
    sql = """
        SELECT e.*,
               c.title    AS course_title,
               c.code     AS course_code,
               c.credits  AS credits,
               c.semester AS semester,
               p.first_name || ' ' || p.last_name AS professor_name
        FROM   enrollments   e
        JOIN   courses       c ON c.course_id    = e.course_id
        LEFT JOIN professors p ON p.professor_id = c.professor_id
        WHERE  e.student_id = %s
        ORDER BY e.enrolled_on DESC
    """
    return _fetchall(sql, (student_id,))


def get_course_enrollments(course_id: int) -> list[dict]:
    """Return all students enrolled in a course."""
    sql = """
        SELECT e.*,
               s.first_name || ' ' || s.last_name AS student_name,
               s.email                             AS student_email,
               d.name                              AS department_name
        FROM   enrollments e
        JOIN   students    s ON s.student_id    = e.student_id
        JOIN   departments d ON d.department_id = s.department_id
        WHERE  e.course_id = %s
        ORDER BY s.last_name
    """
    return _fetchall(sql, (course_id,))


def update_grade(student_id: int, course_id: int, grade: float) -> int:
    """
    Update a student's grade for a specific course.
    Also sets status to 'completed' automatically.
    """
    sql = """
        UPDATE enrollments
        SET    grade = %s, status = 'completed'
        WHERE  student_id = %s AND course_id = %s
    """
    return _execute(sql, (grade, student_id, course_id))


def drop_enrollment(student_id: int, course_id: int) -> int:
    """Mark an enrollment as dropped (soft delete — keeps the record)."""
    sql = """
        UPDATE enrollments
        SET    status = 'dropped'
        WHERE  student_id = %s AND course_id = %s
    """
    return _execute(sql, (student_id, course_id))


def delete_enrollment(enrollment_id: int) -> int:
    """Hard delete an enrollment record entirely."""
    return _execute(
        "DELETE FROM enrollments WHERE enrollment_id = %s",
        (enrollment_id,)
    )


# =============================================================
#  QUICK SELF-TEST
#  Run:  python src/crud.py
#  This will read-only query each table and print row counts.
# =============================================================

if __name__ == "__main__":
    print("\n  Testing CRUD read operations...\n")

    depts = get_all_departments()
    print(f"  Departments  : {len(depts)} rows")
    for d in depts:
        print(f"    [{d['code']}] {d['name']}")

    students = get_all_students()
    print(f"\n  Students     : {len(students)} rows")

    professors = get_all_professors()
    print(f"  Professors   : {len(professors)} rows")

    courses = get_all_courses()
    print(f"  Courses      : {len(courses)} rows")
    for c in courses:
        print(f"    [{c['code']}] {c['title']}  — {c['enrolled_count']} enrolled")

    enrollments = get_student_enrollments(1)
    print(f"\n  Enrollments for student_id=1 : {len(enrollments)} courses")
    for e in enrollments:
        print(f"    {e['course_code']} — grade: {e['grade']}  status: {e['status']}")

    print("\n  All CRUD reads passed.\n")