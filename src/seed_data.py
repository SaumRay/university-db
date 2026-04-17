# =============================================================
#  University Management System — seed_data.py
#  Populates all 6 tables with realistic, consistent data.
#
#  Usage:
#    python seed_data.py             # defaults to SQLite
#    python seed_data.py --db sqlite
#    python seed_data.py --db postgresql
#
#  PostgreSQL: set the DB_URL env variable, e.g.
#    export DB_URL="postgresql://user:pass@localhost/university_db"
# =============================================================

import argparse
import os

from dotenv import load_dotenv
load_dotenv()
import sqlite3
from datetime import date

# ── optional PostgreSQL driver ────────────────────────────────
try:
    import psycopg2
    import psycopg2.extras
    HAS_PSYCOPG2 = True
except ImportError:
    HAS_PSYCOPG2 = False


# =============================================================
#  SEED DATA
#  Ordered so that FK parents are always inserted before
#  their children: departments → students/professors →
#  courses → enrollments  (audit_log is trigger-populated)
# =============================================================

DEPARTMENTS = [
    # (name, code, established_on)
    ("Computer Science & Engineering", "CSE",  "1985-07-15"),
    ("Electronics & Communication",    "ECE",  "1988-03-22"),
    ("Mechanical Engineering",         "ME",   "1980-01-10"),
    ("Data Science & AI",              "DSAI", "2018-08-01"),
    ("Business Administration",        "MBA",  "1995-06-30"),
]

# dept codes used below map to 1-based SERIAL ids after insert
DEPT = {code: idx + 1 for idx, (_, code, _) in enumerate(DEPARTMENTS)}

STUDENTS = [
    # (first, last, email, phone, dob, enrollment_date, gpa, dept_code)
    ("Aarav",    "Sharma",    "aarav.sharma@uni.edu",    "9876543210", "2002-04-12", "2021-08-01", 8.75, "CSE"),
    ("Priya",    "Nair",      "priya.nair@uni.edu",      "9876543211", "2003-01-25", "2022-08-01", 9.10, "CSE"),
    ("Rohan",    "Mehta",     "rohan.mehta@uni.edu",     "9876543212", "2002-11-03", "2021-08-01", 7.40, "ECE"),
    ("Sneha",    "Iyer",      "sneha.iyer@uni.edu",      "9876543213", "2003-05-18", "2022-08-01", 8.20, "ECE"),
    ("Karan",    "Verma",     "karan.verma@uni.edu",     "9876543214", "2001-09-30", "2020-08-01", 6.95, "ME"),
    ("Ananya",   "Reddy",     "ananya.reddy@uni.edu",    "9876543215", "2002-07-22", "2021-08-01", 9.30, "DSAI"),
    ("Vikram",   "Singh",     "vikram.singh@uni.edu",    "9876543216", "2003-02-14", "2022-08-01", 7.80, "DSAI"),
    ("Divya",    "Pillai",    "divya.pillai@uni.edu",    "9876543217", "2002-12-05", "2021-08-01", 8.55, "MBA"),
    ("Arjun",    "Kapoor",    "arjun.kapoor@uni.edu",    "9876543218", "2001-06-17", "2020-08-01", 7.20, "CSE"),
    ("Meera",    "Joshi",     "meera.joshi@uni.edu",     "9876543219", "2003-08-09", "2022-08-01", 8.90, "DSAI"),
    ("Rahul",    "Gupta",     "rahul.gupta@uni.edu",     "9876543220", "2002-03-28", "2021-08-01", 6.60, "ME"),
    ("Kavya",    "Menon",     "kavya.menon@uni.edu",     "9876543221", "2003-10-11", "2022-08-01", 9.00, "ECE"),
    ("Siddharth","Patel",     "siddharth.patel@uni.edu", "9876543222", "2001-12-20", "2020-08-01", 7.50, "MBA"),
    ("Ishita",   "Bose",      "ishita.bose@uni.edu",     "9876543223", "2002-05-04", "2021-08-01", 8.10, "CSE"),
    ("Aditya",   "Kumar",     "aditya.kumar@uni.edu",    "9876543224", "2003-07-16", "2022-08-01", 7.65, "DSAI"),
]

PROFESSORS = [
    # (first, last, email, phone, hire_date, designation, dept_code)
    ("Dr. Ramesh",  "Krishnan",  "r.krishnan@uni.edu",  "9800000001", "2010-06-01", "Professor",           "CSE"),
    ("Dr. Sunita",  "Rao",       "s.rao@uni.edu",       "9800000002", "2015-03-15", "Associate Professor", "CSE"),
    ("Dr. Anil",    "Bhatt",     "a.bhatt@uni.edu",     "9800000003", "2012-08-20", "Professor",           "ECE"),
    ("Dr. Kavitha", "Nambiar",   "k.nambiar@uni.edu",   "9800000004", "2018-01-10", "Assistant Professor", "ECE"),
    ("Dr. Suresh",  "Pandey",    "s.pandey@uni.edu",    "9800000005", "2008-11-05", "Professor",           "ME"),
    ("Dr. Preethi", "Varma",     "p.varma@uni.edu",     "9800000006", "2020-07-01", "Assistant Professor", "DSAI"),
    ("Dr. Mohan",   "Das",       "m.das@uni.edu",       "9800000007", "2016-04-18", "Associate Professor", "DSAI"),
    ("Dr. Lakshmi", "Iyer",      "l.iyer@uni.edu",      "9800000008", "2011-09-23", "Professor",           "MBA"),
]

# professor codes (1-based SERIAL) for readability below
PROF = {last: idx + 1 for idx, (_, last, *_) in enumerate(PROFESSORS)}

COURSES = [
    # (title, code, credits, max_seats, semester, dept_code, prof_last)
    ("Data Structures & Algorithms",    "CS101",   4, 60, "Spring 2025", "CSE",  "Krishnan"),
    ("Database Management Systems",     "CS201",   4, 60, "Spring 2025", "CSE",  "Rao"),
    ("Operating Systems",               "CS301",   3, 55, "Spring 2025", "CSE",  "Krishnan"),
    ("Digital Signal Processing",       "EC101",   4, 50, "Spring 2025", "ECE",  "Bhatt"),
    ("VLSI Design",                     "EC201",   3, 45, "Spring 2025", "ECE",  "Nambiar"),
    ("Thermodynamics",                  "ME101",   4, 60, "Spring 2025", "ME",   "Pandey"),
    ("Machine Learning",                "DS101",   4, 70, "Spring 2025", "DSAI", "Varma"),
    ("Deep Learning & Neural Networks", "DS201",   3, 50, "Spring 2025", "DSAI", "Das"),
    ("Business Strategy",               "MB101",   3, 80, "Spring 2025", "MBA",  "Iyer"),
    ("Python for Data Science",         "DS102",   3, 65, "Spring 2025", "DSAI", "Varma"),
]

# course codes map to 1-based SERIAL ids after insert
COURSE = {code: idx + 1 for idx, (_, code, *_) in enumerate(COURSES)}

# student index (1-based) → last name for readability
def sid(last_name):
    """Return 1-based student_id for a given last name."""
    names = [s[1] for s in STUDENTS]
    return names.index(last_name) + 1

ENROLLMENTS = [
    # (student_last, course_code, enrolled_on, grade, status)
    # --- CSE students ---
    ("Sharma",    "CS101", "2025-01-10", 8.50, "completed"),
    ("Sharma",    "CS201", "2025-01-10", 9.00, "completed"),
    ("Sharma",    "DS101", "2025-01-11", 8.75, "active"),
    ("Nair",      "CS101", "2025-01-10", 9.50, "completed"),
    ("Nair",      "CS201", "2025-01-10", 9.20, "completed"),
    ("Nair",      "CS301", "2025-01-11", 8.80, "active"),
    ("Kapoor",    "CS101", "2025-01-10", 7.00, "completed"),
    ("Kapoor",    "CS301", "2025-01-11", 7.40, "active"),
    ("Bose",      "CS101", "2025-01-10", 8.20, "completed"),
    ("Bose",      "CS201", "2025-01-10", 8.00, "active"),
    # --- ECE students ---
    ("Mehta",     "EC101", "2025-01-10", 7.80, "completed"),
    ("Mehta",     "EC201", "2025-01-10", 7.00, "active"),
    ("Mehta",     "DS101", "2025-01-12", 6.50, "active"),
    ("Iyer",      "EC101", "2025-01-10", 8.50, "completed"),
    ("Iyer",      "EC201", "2025-01-11", 8.00, "active"),
    ("Menon",     "EC101", "2025-01-10", 9.20, "completed"),
    ("Menon",     "EC201", "2025-01-11", 9.00, "active"),
    # --- ME students ---
    ("Verma",     "ME101", "2025-01-10", 6.80, "completed"),
    ("Verma",     "CS101", "2025-01-12", 6.50, "dropped"),   # dropped — interesting for queries
    ("Gupta",     "ME101", "2025-01-10", 6.40, "completed"),
    ("Gupta",     "DS101", "2025-01-13", None, "active"),    # not graded yet
    # --- DSAI students ---
    ("Reddy",     "DS101", "2025-01-10", 9.50, "completed"),
    ("Reddy",     "DS201", "2025-01-10", 9.20, "completed"),
    ("Reddy",     "DS102", "2025-01-11", 9.00, "active"),
    ("Singh",     "DS101", "2025-01-10", 7.80, "completed"),
    ("Singh",     "DS201", "2025-01-11", 7.60, "active"),
    ("Joshi",     "DS101", "2025-01-10", 9.00, "completed"),
    ("Joshi",     "DS201", "2025-01-10", 8.80, "completed"),
    ("Joshi",     "DS102", "2025-01-11", 9.20, "active"),
    ("Kumar",     "DS101", "2025-01-10", 7.40, "active"),
    ("Kumar",     "DS102", "2025-01-11", 8.00, "active"),
    # --- MBA students ---
    ("Pillai",    "MB101", "2025-01-10", 8.50, "completed"),
    ("Pillai",    "DS101", "2025-01-13", 8.00, "active"),    # cross-dept enrollment
    ("Patel",     "MB101", "2025-01-10", 7.40, "completed"),
    ("Patel",     "CS201", "2025-01-14", None, "active"),    # cross-dept, ungraded
]


# =============================================================
#  DB ADAPTER
#  A tiny wrapper so the rest of the code works identically
#  with both sqlite3 and psycopg2.
# =============================================================

class DB:
    """Thin adapter: normalises placeholder style and last-insert-id."""

    def __init__(self, engine: str):
        self.engine = engine
        if engine == "sqlite":
            self.conn = sqlite3.connect("university.db")
            self.ph   = "?"          # SQLite placeholder
        else:
            if not HAS_PSYCOPG2:
                raise RuntimeError("psycopg2 not installed. Run: pip install psycopg2-binary")
            url = os.getenv("DB_URL", "postgresql://postgres:postgres@localhost/university_db")
            self.conn = psycopg2.connect(url)
            self.ph   = "%s"         # PostgreSQL placeholder

    def cursor(self):
        return self.conn.cursor()

    def execute(self, cur, sql: str, params=()):
        """Swap ? ↔ %s automatically so callers always write ?."""
        if self.engine == "postgresql":
            sql = sql.replace("?", "%s")
        cur.execute(sql, params)

    def last_id(self, cur, table: str, pk: str) -> int:
        """Return the id of the most-recently inserted row."""
        if self.engine == "sqlite":
            return cur.lastrowid
        else:
            cur.execute(f"SELECT currval(pg_get_serial_sequence('{table}', '{pk}'))")
            return cur.fetchone()[0]

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()


# =============================================================
#  INSERT HELPERS
# =============================================================

def insert_departments(db: DB, cur) -> dict:
    """Insert departments, return {code: id} map."""
    sql = """
        INSERT INTO departments (name, code, established_on)
        VALUES (?, ?, ?)
    """
    id_map = {}
    for name, code, est in DEPARTMENTS:
        db.execute(cur, sql, (name, code, est))
        id_map[code] = db.last_id(cur, "departments", "department_id")
        print(f"  ✓ Department [{code}]  id={id_map[code]}")
    return id_map


def insert_students(db: DB, cur, dept_ids: dict) -> dict:
    """Insert students, return {last_name: id} map."""
    sql = """
        INSERT INTO students
            (first_name, last_name, email, phone,
             date_of_birth, enrollment_date, gpa, department_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """
    id_map = {}
    for first, last, email, phone, dob, enr, gpa, dept_code in STUDENTS:
        db.execute(cur, sql, (
            first, last, email, phone, dob, enr, gpa, dept_ids[dept_code]
        ))
        id_map[last] = db.last_id(cur, "students", "student_id")
        print(f"  ✓ Student  {first} {last}  id={id_map[last]}")
    return id_map


def insert_professors(db: DB, cur, dept_ids: dict) -> dict:
    """Insert professors, return {last_name: id} map."""
    sql = """
        INSERT INTO professors
            (first_name, last_name, email, phone,
             hire_date, designation, department_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    id_map = {}
    for first, last, email, phone, hire, desig, dept_code in PROFESSORS:
        # Strip "Dr." prefix from first name for storage cleanliness
        clean_first = first.replace("Dr. ", "").strip()
        db.execute(cur, sql, (
            clean_first, last, email, phone, hire, desig, dept_ids[dept_code]
        ))
        id_map[last] = db.last_id(cur, "professors", "professor_id")
        print(f"  ✓ Professor {first} {last}  id={id_map[last]}")
    return id_map


def insert_courses(db: DB, cur, dept_ids: dict, prof_ids: dict) -> dict:
    """Insert courses, return {code: id} map."""
    sql = """
        INSERT INTO courses
            (title, code, credits, max_seats,
             semester, department_id, professor_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    id_map = {}
    for title, code, credits, seats, sem, dept_code, prof_last in COURSES:
        db.execute(cur, sql, (
            title, code, credits, seats,
            sem, dept_ids[dept_code], prof_ids[prof_last]
        ))
        id_map[code] = db.last_id(cur, "courses", "course_id")
        print(f"  \u2713 Course [{code}] '{title}'  id={id_map[code]}")
    return id_map


def insert_enrollments(db: DB, cur, student_ids: dict, course_ids: dict):
    """Insert enrollments."""
    sql = """
        INSERT INTO enrollments
            (student_id, course_id, enrolled_on, grade, status)
        VALUES (?, ?, ?, ?, ?)
    """
    count = 0
    for s_last, c_code, enr_on, grade, status in ENROLLMENTS:
        db.execute(cur, sql, (
            student_ids[s_last], course_ids[c_code],
            enr_on, grade, status
        ))
        count += 1
    print(f"  ✓ {count} enrollment rows inserted")


# =============================================================
#  MAIN
# =============================================================

def seed(engine: str = "sqlite"):
    print(f"\n{'='*55}")
    print(f"  Seeding University DB  [{engine.upper()}]")
    print(f"{'='*55}")

    db  = DB(engine)
    cur = db.cursor()

    # ── SQLite: enable FK enforcement (off by default) ────────
    if engine == "sqlite":
        db.execute(cur, "PRAGMA foreign_keys = ON")

    print("\n[1/5] Departments …")
    dept_ids = insert_departments(db, cur)

    print("\n[2/5] Students …")
    student_ids = insert_students(db, cur, dept_ids)

    print("\n[3/5] Professors …")
    prof_ids = insert_professors(db, cur, dept_ids)

    print("\n[4/5] Courses …")
    course_ids = insert_courses(db, cur, dept_ids, prof_ids)

    print("\n[5/5] Enrollments …")
    insert_enrollments(db, cur, student_ids, course_ids)

    db.commit()
    db.close()

    print(f"\n{'='*55}")
    print("  ✅  Seed complete — all tables populated.")
    print(f"{'='*55}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Seed the University Management System database."
    )
    parser.add_argument(
        "--db",
        choices=["sqlite", "postgresql"],
        default="sqlite",
        help="Target database engine (default: sqlite)",
    )
    args = parser.parse_args()
    seed(args.db)


# =============================================================
#  QUICK VERIFICATION QUERIES
#  After seeding, run these in your SQL client to confirm:
#
#  -- Row counts
#  SELECT 'departments'  AS tbl, COUNT(*) FROM departments
#  UNION ALL
#  SELECT 'students',           COUNT(*) FROM students
#  UNION ALL
#  SELECT 'professors',         COUNT(*) FROM professors
#  UNION ALL
#  SELECT 'courses',            COUNT(*) FROM courses
#  UNION ALL
#  SELECT 'enrollments',        COUNT(*) FROM enrollments;
#
#  -- Cross-dept enrollments (MBA student in DS101 etc.)
#  SELECT s.first_name, s.last_name, d.code AS student_dept,
#         c.code AS course, cd.code AS course_dept
#  FROM   enrollments e
#  JOIN   students    s  ON s.student_id    = e.student_id
#  JOIN   courses     c  ON c.course_id     = e.course_id
#  JOIN   departments d  ON d.department_id = s.department_id
#  JOIN   departments cd ON cd.department_id = c.department_id
#  WHERE  d.department_id != cd.department_id;
#
#  -- Ungraded enrollments
#  SELECT s.first_name, c.code, e.status
#  FROM   enrollments e
#  JOIN   students s ON s.student_id = e.student_id
#  JOIN   courses  c ON c.course_id  = e.course_id
#  WHERE  e.grade IS NULL;
#
# =============================================================