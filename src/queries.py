# =============================================================
#  queries.py
#  Advanced read queries — joins, aggregations, CTEs,
#  window functions, and reports.
#  All functions return lists of plain dicts.
#
#  Run self-test:  python src/queries.py
# =============================================================

from config import get_connection, get_cursor


def _fetchall(sql: str, params: tuple = ()) -> list[dict]:
    conn = get_connection()
    cur  = get_cursor(conn)
    cur.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# =============================================================
#  1. STUDENT TRANSCRIPT
#  Full grade card for one student — uses the view we created.
# =============================================================

def get_transcript(student_id: int) -> list[dict]:
    """Return all enrollment rows for a student from the view."""
    return _fetchall(
        "SELECT * FROM student_transcript WHERE student_id = %s ORDER BY enrolled_on",
        (student_id,)
    )


# =============================================================
#  2. GPA REPORT — all students ranked by GPA
#  Uses window function RANK() to assign position per dept.
# =============================================================

def gpa_report() -> list[dict]:
    """
    Return all students with their GPA and their rank
    within their department (window function).
    """
    sql = """
        SELECT
            s.student_id,
            s.first_name || ' ' || s.last_name         AS student_name,
            d.code                                       AS dept_code,
            s.gpa,
            RANK() OVER (
                PARTITION BY s.department_id
                ORDER BY s.gpa DESC
            )                                            AS dept_rank,
            RANK() OVER (ORDER BY s.gpa DESC)            AS overall_rank
        FROM   students    s
        JOIN   departments d ON d.department_id = s.department_id
        ORDER  BY s.gpa DESC
    """
    return _fetchall(sql)


# =============================================================
#  3. TOP STUDENT PER DEPARTMENT
#  Uses CTE + window function to find the #1 student in each dept.
# =============================================================

def top_students_per_department() -> list[dict]:
    """
    Return the highest-GPA student from each department.
    Classic interview query: CTE + RANK() + filter on rank=1.
    """
    sql = """
        WITH ranked AS (
            SELECT
                s.student_id,
                s.first_name || ' ' || s.last_name  AS student_name,
                s.email,
                s.gpa,
                d.name                               AS department_name,
                d.code                               AS dept_code,
                RANK() OVER (
                    PARTITION BY s.department_id
                    ORDER BY s.gpa DESC
                ) AS rnk
            FROM   students    s
            JOIN   departments d ON d.department_id = s.department_id
        )
        SELECT student_id, student_name, email, gpa,
               department_name, dept_code
        FROM   ranked
        WHERE  rnk = 1
        ORDER  BY gpa DESC
    """
    return _fetchall(sql)


# =============================================================
#  4. COURSE POPULARITY REPORT
#  Ranks courses by enrollment count using window function.
# =============================================================

def course_popularity_report() -> list[dict]:
    """
    Return courses ranked by how many students enrolled.
    Includes fill rate (enrolled / max_seats * 100).
    """
    sql = """
        SELECT
            cs.course_code,
            cs.title,
            cs.department_name,
            cs.professor_name,
            cs.total_enrolled,
            cs.max_seats,
            ROUND(cs.total_enrolled * 100.0 / cs.max_seats, 1) AS fill_pct,
            cs.avg_grade,
            cs.ungraded_count,
            RANK() OVER (ORDER BY cs.total_enrolled DESC)       AS popularity_rank
        FROM   course_stats cs
        ORDER  BY popularity_rank
    """
    return _fetchall(sql)


# =============================================================
#  5. CROSS-DEPARTMENT ENROLLMENTS
#  Students taking courses outside their own department.
#  Classic multi-join query.
# =============================================================

def cross_department_enrollments() -> list[dict]:
    """
    Find students enrolled in courses from a different department.
    Useful for spotting interdisciplinary learners.
    """
    sql = """
        SELECT
            s.first_name || ' ' || s.last_name  AS student_name,
            sd.code                              AS student_dept,
            c.code                               AS course_code,
            c.title                              AS course_title,
            cd.code                              AS course_dept,
            e.grade,
            e.status
        FROM   enrollments   e
        JOIN   students      s  ON s.student_id    = e.student_id
        JOIN   departments   sd ON sd.department_id = s.department_id
        JOIN   courses       c  ON c.course_id     = e.course_id
        JOIN   departments   cd ON cd.department_id = c.department_id
        WHERE  s.department_id != c.department_id
        ORDER  BY student_name
    """
    return _fetchall(sql)


# =============================================================
#  6. UNGRADED ENROLLMENTS
#  Students who are enrolled but haven't received a grade yet.
# =============================================================

def ungraded_enrollments() -> list[dict]:
    """Return all active enrollments where grade IS NULL."""
    sql = """
        SELECT
            s.first_name || ' ' || s.last_name  AS student_name,
            d.code                               AS dept_code,
            c.code                               AS course_code,
            c.title                              AS course_title,
            e.enrolled_on,
            e.status
        FROM   enrollments   e
        JOIN   students      s  ON s.student_id    = e.student_id
        JOIN   departments   d  ON d.department_id = s.department_id
        JOIN   courses       c  ON c.course_id     = e.course_id
        WHERE  e.grade IS NULL
        ORDER  BY student_name
    """
    return _fetchall(sql)


# =============================================================
#  7. DEPARTMENT SUMMARY REPORT
#  One row per department — aggregated stats.
#  Uses subqueries + GROUP BY.
# =============================================================

def department_summary() -> list[dict]:
    """
    Return per-department stats:
    student count, professor count, course count, avg GPA.
    """
    sql = """
        SELECT
            d.department_id,
            d.name                          AS department_name,
            d.code,
            COUNT(DISTINCT s.student_id)    AS student_count,
            COUNT(DISTINCT p.professor_id)  AS professor_count,
            COUNT(DISTINCT c.course_id)     AS course_count,
            ROUND(AVG(s.gpa), 2)            AS avg_gpa,
            MAX(s.gpa)                      AS highest_gpa,
            MIN(s.gpa)                      AS lowest_gpa
        FROM       departments  d
        LEFT JOIN  students     s ON s.department_id  = d.department_id
        LEFT JOIN  professors   p ON p.department_id  = d.department_id
        LEFT JOIN  courses      c ON c.department_id  = d.department_id
        GROUP BY   d.department_id, d.name, d.code
        ORDER BY   student_count DESC
    """
    return _fetchall(sql)


# =============================================================
#  8. RUNNING GPA OVER TIME (Window function)
#  Shows how each student's cumulative avg grade evolved
#  as they completed courses — ordered by enrollment date.
# =============================================================

def running_gpa(student_id: int) -> list[dict]:
    """
    Return a row per completed enrollment showing the
    running average grade up to that point in time.
    Great demonstration of window functions.
    """
    sql = """
        SELECT
            c.code                                       AS course_code,
            c.title,
            e.grade,
            e.enrolled_on,
            ROUND(
                AVG(e.grade) OVER (
                    PARTITION BY e.student_id
                    ORDER BY e.enrolled_on
                    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                ), 2
            )                                            AS running_avg_grade
        FROM   enrollments e
        JOIN   courses     c ON c.course_id = e.course_id
        WHERE  e.student_id = %s
          AND  e.grade IS NOT NULL
        ORDER  BY e.enrolled_on
    """
    return _fetchall(sql, (student_id,))


# =============================================================
#  9. AUDIT LOG — recent activity
# =============================================================

def recent_audit_log(limit: int = 20) -> list[dict]:
    """Return the most recent audit log entries."""
    return _fetchall(
        "SELECT * FROM audit_log ORDER BY changed_at DESC LIMIT %s",
        (limit,)
    )


# =============================================================
#  SELF-TEST
# =============================================================

if __name__ == "__main__":
    from pprint import pprint

    print("\n" + "="*55)
    print("  queries.py — self test")
    print("="*55)

    print("\n[1] GPA Report (top 5):")
    for r in gpa_report()[:5]:
        print(f"  #{r['overall_rank']} {r['student_name']:20s} GPA={r['gpa']}  dept_rank=#{r['dept_rank']} [{r['dept_code']}]")

    print("\n[2] Top student per department:")
    for r in top_students_per_department():
        print(f"  [{r['dept_code']}] {r['student_name']:20s} GPA={r['gpa']}")

    print("\n[3] Course popularity:")
    for r in course_popularity_report():
        print(f"  #{r['popularity_rank']} [{r['course_code']}] {r['total_enrolled']} enrolled  fill={r['fill_pct']}%  avg_grade={r['avg_grade']}")

    print("\n[4] Cross-dept enrollments:")
    for r in cross_department_enrollments():
        print(f"  {r['student_name']:20s} [{r['student_dept']}] → {r['course_code']} [{r['course_dept']}]  grade={r['grade']}")

    print("\n[5] Ungraded enrollments:")
    for r in ungraded_enrollments():
        print(f"  {r['student_name']:20s} → {r['course_code']}  status={r['status']}")

    print("\n[6] Department summary:")
    for r in department_summary():
        print(f"  [{r['code']}] students={r['student_count']}  profs={r['professor_count']}  avg_gpa={r['avg_gpa']}")

    print("\n[7] Running GPA for student_id=1:")
    for r in running_gpa(1):
        print(f"  {r['course_code']}  grade={r['grade']}  running_avg={r['running_avg_grade']}")

    print("\n[8] Transcript for student_id=2:")
    for r in get_transcript(2):
        print(f"  {r['course_code']} {r['course_title']:35s} grade={r['grade']}  status={r['enrollment_status']}")

    print("\n  All queries passed.\n")