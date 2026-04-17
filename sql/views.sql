-- =============================================================
--  views.sql
--  Run once after schema.sql:
--    psql -U postgres -d university_db -f sql/views.sql
-- =============================================================

-- drop first so file is safe to re-run
DROP VIEW IF EXISTS course_stats;
DROP VIEW IF EXISTS student_transcript;


-- -------------------------------------------------------------
--  VIEW 1: student_transcript
--  One row per enrollment.
--  Shows everything needed to print a student's grade card.
-- -------------------------------------------------------------
CREATE VIEW student_transcript AS
SELECT
    s.student_id,
    s.first_name || ' ' || s.last_name     AS student_name,
    s.email                                 AS student_email,
    d.code                                  AS dept_code,
    c.code                                  AS course_code,
    c.title                                 AS course_title,
    c.credits,
    c.semester,
    e.grade,
    e.status                                AS enrollment_status,
    e.enrolled_on,
    p.first_name || ' ' || p.last_name      AS professor_name
FROM       enrollments   e
JOIN       students      s  ON s.student_id    = e.student_id
JOIN       courses       c  ON c.course_id     = e.course_id
JOIN       departments   d  ON d.department_id = s.department_id
LEFT JOIN  professors    p  ON p.professor_id  = c.professor_id;


-- -------------------------------------------------------------
--  VIEW 2: course_stats
--  One row per course.
--  Aggregates enrollment counts and grade statistics.
-- -------------------------------------------------------------
CREATE VIEW course_stats AS
SELECT
    c.course_id,
    c.code                                  AS course_code,
    c.title,
    c.credits,
    c.semester,
    c.max_seats,
    d.name                                  AS department_name,
    p.first_name || ' ' || p.last_name      AS professor_name,
    COUNT(e.enrollment_id)                  AS total_enrolled,
    c.max_seats - COUNT(e.enrollment_id)    AS seats_remaining,
    ROUND(AVG(e.grade), 2)                  AS avg_grade,
    MAX(e.grade)                            AS highest_grade,
    MIN(e.grade)                            AS lowest_grade,
    COUNT(e.grade)                          AS graded_count,
    COUNT(*) - COUNT(e.grade)               AS ungraded_count
FROM       courses       c
JOIN       departments   d  ON d.department_id = c.department_id
LEFT JOIN  professors    p  ON p.professor_id  = c.professor_id
LEFT JOIN  enrollments   e  ON e.course_id     = c.course_id
GROUP BY
    c.course_id, c.code, c.title, c.credits,
    c.semester, c.max_seats, d.name,
    p.first_name, p.last_name;


-- =============================================================
--  VERIFY — run these after applying the file:
--
--  SELECT * FROM student_transcript WHERE student_id = 1;
--  SELECT course_code, total_enrolled, avg_grade FROM course_stats;
-- =============================================================