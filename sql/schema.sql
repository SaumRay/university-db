-- =============================================================
--  University Management System — schema.sql
--  Run this file once to create all tables in university_db
--  Safe to re-run: drops tables in correct FK order first
-- =============================================================


-- -------------------------------------------------------------
--  CLEANUP — drop in reverse dependency order
-- -------------------------------------------------------------
DROP TABLE IF EXISTS audit_log    CASCADE;
DROP TABLE IF EXISTS enrollments  CASCADE;
DROP TABLE IF EXISTS courses      CASCADE;
DROP TABLE IF EXISTS professors   CASCADE;
DROP TABLE IF EXISTS students     CASCADE;
DROP TABLE IF EXISTS departments  CASCADE;


-- -------------------------------------------------------------
--  1. DEPARTMENTS
--  The top-level entity. Every student, professor, and course
--  belongs to exactly one department.
-- -------------------------------------------------------------
CREATE TABLE departments (
    department_id   SERIAL          PRIMARY KEY,
    name            VARCHAR(100)    NOT NULL UNIQUE,
    code            VARCHAR(10)     NOT NULL UNIQUE,   -- e.g. "CSE", "ECE"
    established_on  DATE            NOT NULL,
    created_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);


-- -------------------------------------------------------------
--  2. STUDENTS
--  Each student belongs to one department.
--  gpa is managed automatically by a trigger (Phase 3).
-- -------------------------------------------------------------
CREATE TABLE students (
    student_id      SERIAL          PRIMARY KEY,
    first_name      VARCHAR(50)     NOT NULL,
    last_name       VARCHAR(50)     NOT NULL,
    email           VARCHAR(100)    NOT NULL UNIQUE,
    phone           VARCHAR(15),
    date_of_birth   DATE            NOT NULL,
    enrollment_date DATE            NOT NULL DEFAULT CURRENT_DATE,
    gpa             NUMERIC(3, 2)   DEFAULT 0.00
                                    CHECK (gpa >= 0.00 AND gpa <= 10.00),
    department_id   INT             NOT NULL
                                    REFERENCES departments(department_id)
                                    ON DELETE RESTRICT,
    created_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);


-- -------------------------------------------------------------
--  3. PROFESSORS
--  Each professor belongs to one department and can teach
--  multiple courses.
-- -------------------------------------------------------------
CREATE TABLE professors (
    professor_id    SERIAL          PRIMARY KEY,
    first_name      VARCHAR(50)     NOT NULL,
    last_name       VARCHAR(50)     NOT NULL,
    email           VARCHAR(100)    NOT NULL UNIQUE,
    phone           VARCHAR(15),
    hire_date       DATE            NOT NULL DEFAULT CURRENT_DATE,
    designation     VARCHAR(50)     DEFAULT 'Assistant Professor',
    department_id   INT             NOT NULL
                                    REFERENCES departments(department_id)
                                    ON DELETE RESTRICT,
    created_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);


-- -------------------------------------------------------------
--  4. COURSES
--  Each course belongs to a department and is assigned to one
--  professor. max_seats enforces enrollment capacity.
-- -------------------------------------------------------------
CREATE TABLE courses (
    course_id       SERIAL          PRIMARY KEY,
    title           VARCHAR(150)    NOT NULL,
    code            VARCHAR(15)     NOT NULL UNIQUE,   -- e.g. "CS101"
    credits         INT             NOT NULL
                                    CHECK (credits BETWEEN 1 AND 6),
    max_seats       INT             NOT NULL DEFAULT 60
                                    CHECK (max_seats > 0),
    semester        VARCHAR(20)     NOT NULL,          -- e.g. "Spring 2025"
    department_id   INT             NOT NULL
                                    REFERENCES departments(department_id)
                                    ON DELETE RESTRICT,
    professor_id    INT
                                    REFERENCES professors(professor_id)
                                    ON DELETE SET NULL,
    created_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP
);


-- -------------------------------------------------------------
--  5. ENROLLMENTS
--  Junction table linking students to courses.
--  A student can enroll in the same course only once per
--  semester (enforced by unique constraint).
--  grade uses a 10-point scale; NULL means not graded yet.
-- -------------------------------------------------------------
CREATE TABLE enrollments (
    enrollment_id   SERIAL          PRIMARY KEY,
    student_id      INT             NOT NULL
                                    REFERENCES students(student_id)
                                    ON DELETE CASCADE,
    course_id       INT             NOT NULL
                                    REFERENCES courses(course_id)
                                    ON DELETE CASCADE,
    enrolled_on     DATE            NOT NULL DEFAULT CURRENT_DATE,
    grade           NUMERIC(4, 2)
                                    CHECK (grade >= 0.00 AND grade <= 10.00),
    status          VARCHAR(20)     NOT NULL DEFAULT 'active'
                                    CHECK (status IN ('active', 'dropped', 'completed')),

    -- A student cannot enroll in the same course twice
    UNIQUE (student_id, course_id)
);


-- -------------------------------------------------------------
--  6. AUDIT_LOG
--  Automatically populated by triggers (Phase 3).
--  Records every INSERT / UPDATE / DELETE on key tables
--  so we have a full history of changes.
-- -------------------------------------------------------------
CREATE TABLE audit_log (
    log_id          SERIAL          PRIMARY KEY,
    table_name      VARCHAR(50)     NOT NULL,
    operation       VARCHAR(10)     NOT NULL
                                    CHECK (operation IN ('INSERT', 'UPDATE', 'DELETE')),
    record_id       INT             NOT NULL,
    changed_at      TIMESTAMP       DEFAULT CURRENT_TIMESTAMP,
    changed_by      VARCHAR(100)    DEFAULT CURRENT_USER,
    details         TEXT            -- human-readable summary of what changed
);


-- =============================================================
--  QUICK SANITY CHECK
--  Run this after executing the file to confirm all 6 tables
--  were created successfully:
--
--    SELECT table_name FROM information_schema.tables
--    WHERE table_schema = 'public'
--    ORDER BY table_name;
--
-- =============================================================