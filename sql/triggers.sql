-- =============================================================
--  triggers.sql
--  Run once after schema.sql:
--    psql -U postgres -d university_db -f sql/triggers.sql
--
--  TRIGGER 1: auto_update_gpa
--    Fires AFTER INSERT OR UPDATE on enrollments.
--    Recalculates GPA for the affected student and writes
--    it back to students.gpa automatically.
--
--  TRIGGER 2: audit_enrollments
--    Fires AFTER INSERT, UPDATE, DELETE on enrollments.
--    Writes a human-readable record to audit_log.
-- =============================================================


-- -------------------------------------------------------------
--  TRIGGER 1 — auto_update_gpa
-- -------------------------------------------------------------

-- drop existing trigger + function safely
DROP TRIGGER IF EXISTS trg_auto_update_gpa ON enrollments;
DROP FUNCTION IF EXISTS fn_update_student_gpa();

CREATE OR REPLACE FUNCTION fn_update_student_gpa()
RETURNS TRIGGER AS $$
DECLARE
    affected_student_id INT;
    new_gpa             NUMERIC(3,2);
BEGIN
    -- Determine which student was affected
    -- DELETE passes data via OLD; INSERT/UPDATE via NEW
    IF TG_OP = 'DELETE' THEN
        affected_student_id := OLD.student_id;
    ELSE
        affected_student_id := NEW.student_id;
    END IF;

    -- Recalculate GPA as average of all non-NULL grades
    -- for this student across all their enrollments
    SELECT ROUND(AVG(grade), 2)
    INTO   new_gpa
    FROM   enrollments
    WHERE  student_id = affected_student_id
      AND  grade IS NOT NULL;

    -- If student has no graded courses yet, keep GPA at 0
    UPDATE students
    SET    gpa = COALESCE(new_gpa, 0.00)
    WHERE  student_id = affected_student_id;

    -- Triggers must return the row for AFTER triggers
    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    ELSE
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;


CREATE TRIGGER trg_auto_update_gpa
AFTER INSERT OR UPDATE OF grade OR DELETE
ON enrollments
FOR EACH ROW
EXECUTE FUNCTION fn_update_student_gpa();


-- -------------------------------------------------------------
--  TRIGGER 2 — audit_enrollments
-- -------------------------------------------------------------

DROP TRIGGER IF EXISTS trg_audit_enrollments ON enrollments;
DROP FUNCTION IF EXISTS fn_audit_enrollments();

CREATE OR REPLACE FUNCTION fn_audit_enrollments()
RETURNS TRIGGER AS $$
DECLARE
    detail_msg TEXT;
    rec_id     INT;
BEGIN
    IF TG_OP = 'INSERT' THEN
        rec_id     := NEW.enrollment_id;
        detail_msg := format(
            'Student %s enrolled in course %s | grade: %s | status: %s',
            NEW.student_id, NEW.course_id,
            COALESCE(NEW.grade::TEXT, 'ungraded'),
            NEW.status
        );

    ELSIF TG_OP = 'UPDATE' THEN
        rec_id     := NEW.enrollment_id;
        detail_msg := format(
            'Enrollment %s updated | grade: %s → %s | status: %s → %s',
            NEW.enrollment_id,
            COALESCE(OLD.grade::TEXT, 'ungraded'),
            COALESCE(NEW.grade::TEXT, 'ungraded'),
            OLD.status, NEW.status
        );

    ELSE  -- DELETE
        rec_id     := OLD.enrollment_id;
        detail_msg := format(
            'Enrollment %s deleted | student %s dropped course %s',
            OLD.enrollment_id, OLD.student_id, OLD.course_id
        );
    END IF;

    INSERT INTO audit_log (table_name, operation, record_id, details)
    VALUES ('enrollments', TG_OP, rec_id, detail_msg);

    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    ELSE
        RETURN NEW;
    END IF;
END;
$$ LANGUAGE plpgsql;


CREATE TRIGGER trg_audit_enrollments
AFTER INSERT OR UPDATE OR DELETE
ON enrollments
FOR EACH ROW
EXECUTE FUNCTION fn_audit_enrollments();


-- =============================================================
--  VERIFY — test the triggers immediately after applying:
--
--  -- 1. Update a grade and watch GPA change automatically
--  UPDATE enrollments
--  SET    grade = 9.80
--  WHERE  student_id = 1 AND course_id = 7;
--
--  -- Check new GPA (should have changed)
--  SELECT student_id, first_name, gpa FROM students WHERE student_id = 1;
--
--  -- 2. Check the audit log was written
--  SELECT * FROM audit_log ORDER BY changed_at DESC LIMIT 5;
--
--  -- 3. List all triggers in the database
--  SELECT trigger_name, event_manipulation, event_object_table
--  FROM   information_schema.triggers
--  WHERE  trigger_schema = 'public'
--  ORDER BY trigger_name;
-- =============================================================