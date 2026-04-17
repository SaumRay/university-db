-- =============================================================
--  indexes.sql
--  Run once after schema.sql:
--    psql -U postgres -d university_db -f sql/indexes.sql
--
--  Each index is explained so you understand WHY it exists.
-- =============================================================

-- safe to re-run
DROP INDEX IF EXISTS idx_students_email;
DROP INDEX IF EXISTS idx_students_department;
DROP INDEX IF EXISTS idx_enrollments_student_course;
DROP INDEX IF EXISTS idx_enrollments_course;
DROP INDEX IF EXISTS idx_courses_department;
DROP INDEX IF EXISTS idx_professors_department;


-- -------------------------------------------------------------
--  INDEX 1: B-tree on students.email
--  WHY: email is used for login/search lookups constantly.
--  Without this, every search does a full table scan.
--  With this, PostgreSQL jumps straight to the row.
-- -------------------------------------------------------------
CREATE INDEX idx_students_email
    ON students (email);


-- -------------------------------------------------------------
--  INDEX 2: B-tree on students.department_id
--  WHY: "show all CSE students" queries filter by dept.
--  JOIN between students + departments also benefits.
-- -------------------------------------------------------------
CREATE INDEX idx_students_department
    ON students (department_id);


-- -------------------------------------------------------------
--  INDEX 3: Composite index on enrollments(student_id, course_id)
--  WHY: The most common enrollment query is
--       "give me all courses for student X" — filters by
--       student_id first, then optionally narrows by course_id.
--  Composite order matters: student_id MUST come first.
-- -------------------------------------------------------------
CREATE INDEX idx_enrollments_student_course
    ON enrollments (student_id, course_id);


-- -------------------------------------------------------------
--  INDEX 4: B-tree on enrollments.course_id
--  WHY: "show all students in course X" scans by course_id.
--  Separate from the composite above because this query
--  doesn't filter by student_id at all.
-- -------------------------------------------------------------
CREATE INDEX idx_enrollments_course
    ON enrollments (course_id);


-- -------------------------------------------------------------
--  INDEX 5 & 6: FK indexes on courses + professors
--  WHY: PostgreSQL does NOT auto-index foreign keys.
--       Without these, every JOIN to departments is a seq scan.
-- -------------------------------------------------------------
CREATE INDEX idx_courses_department
    ON courses (department_id);

CREATE INDEX idx_professors_department
    ON professors (department_id);


-- =============================================================
--  EXPLAIN ANALYZE EXAMPLES
--  Run these inside psql AFTER applying this file.
--  Compare the output to running them BEFORE indexes were added
--  (you'll see "Index Scan" instead of "Seq Scan").
--
--  -- Should show: Index Scan on idx_students_email
--  EXPLAIN ANALYZE
--  SELECT * FROM students WHERE email = 'aarav.sharma@uni.edu';
--
--  -- Should show: Index Scan on idx_enrollments_student_course
--  EXPLAIN ANALYZE
--  SELECT * FROM enrollments WHERE student_id = 1;
--
--  -- Should show: Index Scan on idx_enrollments_course
--  EXPLAIN ANALYZE
--  SELECT * FROM enrollments WHERE course_id = 7;
--
--  -- List all indexes on our tables:
--  SELECT indexname, tablename, indexdef
--  FROM   pg_indexes
--  WHERE  tablename IN
--         ('students','enrollments','courses','professors')
--  ORDER BY tablename, indexname;
-- =============================================================