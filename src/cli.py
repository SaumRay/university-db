# =============================================================
#  cli.py
#  Interactive CLI for the University Management System.
#  Uses `rich` for beautiful table output in the terminal.
#
#  Run:  python src/cli.py
# =============================================================

import sys
import os

# make sure sibling modules (config, crud, queries) are importable
sys.path.insert(0, os.path.dirname(__file__))

from rich.console import Console
from rich.table   import Table
from rich.panel   import Panel
from rich.prompt  import Prompt, IntPrompt
from rich         import box

import crud
import queries

console = Console()


# =============================================================
#  DISPLAY HELPERS
# =============================================================

def print_table(title: str, rows: list[dict], columns: list[str] = None):
    """Render a list-of-dicts as a rich Table."""
    if not rows:
        console.print(f"[yellow]  No records found for '{title}'[/yellow]\n")
        return

    cols = columns or list(rows[0].keys())
    tbl  = Table(title=title, box=box.ROUNDED, header_style="bold cyan",
                 show_lines=True)
    for col in cols:
        tbl.add_column(col.replace("_", " ").title(), overflow="fold")

    for row in rows:
        tbl.add_row(*[str(row.get(c, "")) if row.get(c) is not None else "—"
                      for c in cols])
    console.print(tbl)
    console.print()


def print_header(text: str):
    console.print(Panel(f"[bold white]{text}[/bold white]",
                        style="bold blue", expand=False))
    console.print()


def pause():
    Prompt.ask("\n  [dim]Press Enter to continue[/dim]")


# =============================================================
#  MENU SECTIONS
# =============================================================

# ── DEPARTMENTS ──────────────────────────────────────────────

def menu_departments():
    while True:
        print_header("Departments")
        console.print("  [1] List all departments")
        console.print("  [2] View department by ID")
        console.print("  [3] Add new department")
        console.print("  [4] Update department")
        console.print("  [5] Delete department")
        console.print("  [0] Back\n")

        choice = Prompt.ask("  Choose", choices=["0","1","2","3","4","5"])

        if choice == "1":
            rows = crud.get_all_departments()
            print_table("All Departments", rows,
                        ["department_id","name","code","established_on"])

        elif choice == "2":
            did = IntPrompt.ask("  Department ID")
            row = crud.get_department(did)
            print_table(f"Department {did}", [row] if row else [])

        elif choice == "3":
            name  = Prompt.ask("  Department name")
            code  = Prompt.ask("  Short code (e.g. CSE)").upper()
            est   = Prompt.ask("  Established on (YYYY-MM-DD)")
            row   = crud.create_department(name, code, est)
            console.print(f"\n  [green]Created:[/green] {row}\n")

        elif choice == "4":
            did   = IntPrompt.ask("  Department ID to update")
            name  = Prompt.ask("  New name (leave blank to skip)", default="")
            code  = Prompt.ask("  New code (leave blank to skip)", default="")
            kw    = {}
            if name: kw["name"] = name
            if code: kw["code"] = code.upper()
            n = crud.update_department(did, **kw)
            console.print(f"\n  [green]{n} row(s) updated.[/green]\n")

        elif choice == "5":
            did = IntPrompt.ask("  Department ID to delete")
            confirm = Prompt.ask(f"  Delete department {did}? (yes/no)")
            if confirm.lower() == "yes":
                try:
                    n = crud.delete_department(did)
                    console.print(f"\n  [green]{n} row(s) deleted.[/green]\n")
                except Exception as e:
                    console.print(f"\n  [red]Error: {e}[/red]\n")

        elif choice == "0":
            break


# ── STUDENTS ─────────────────────────────────────────────────

def menu_students():
    while True:
        print_header("Students")
        console.print("  [1] List all students")
        console.print("  [2] View student by ID")
        console.print("  [3] Search students")
        console.print("  [4] Add new student")
        console.print("  [5] Update student GPA")
        console.print("  [6] Delete student")
        console.print("  [7] View student transcript")
        console.print("  [0] Back\n")

        choice = Prompt.ask("  Choose", choices=["0","1","2","3","4","5","6","7"])

        if choice == "1":
            rows = crud.get_all_students()
            print_table("All Students", rows,
                        ["student_id","first_name","last_name",
                         "email","gpa","department_code","enrollment_date"])

        elif choice == "2":
            sid = IntPrompt.ask("  Student ID")
            row = crud.get_student(sid)
            print_table(f"Student {sid}", [row] if row else [])

        elif choice == "3":
            q    = Prompt.ask("  Search (name or email)")
            rows = crud.search_students(q)
            print_table(f"Search: '{q}'", rows,
                        ["student_id","first_name","last_name","email","gpa","department_name"])

        elif choice == "4":
            first  = Prompt.ask("  First name")
            last   = Prompt.ask("  Last name")
            email  = Prompt.ask("  Email")
            dob    = Prompt.ask("  Date of birth (YYYY-MM-DD)")
            did    = IntPrompt.ask("  Department ID")
            row    = crud.create_student(first, last, email, dob, did)
            console.print(f"\n  [green]Created student ID {row['student_id']}[/green]\n")

        elif choice == "5":
            sid = IntPrompt.ask("  Student ID")
            gpa = float(Prompt.ask("  New GPA (0.00 – 10.00)"))
            n   = crud.update_student(sid, gpa=gpa)
            console.print(f"\n  [green]{n} row(s) updated.[/green]\n")

        elif choice == "6":
            sid     = IntPrompt.ask("  Student ID to delete")
            confirm = Prompt.ask(f"  Delete student {sid}? (yes/no)")
            if confirm.lower() == "yes":
                n = crud.delete_student(sid)
                console.print(f"\n  [green]{n} row(s) deleted.[/green]\n")

        elif choice == "7":
            sid  = IntPrompt.ask("  Student ID")
            rows = queries.get_transcript(sid)
            print_table(f"Transcript — Student {sid}", rows,
                        ["course_code","course_title","credits",
                         "semester","grade","enrollment_status","professor_name"])

        elif choice == "0":
            break


# ── PROFESSORS ───────────────────────────────────────────────

def menu_professors():
    while True:
        print_header("Professors")
        console.print("  [1] List all professors")
        console.print("  [2] View professor by ID")
        console.print("  [3] Add new professor")
        console.print("  [4] Update professor")
        console.print("  [0] Back\n")

        choice = Prompt.ask("  Choose", choices=["0","1","2","3","4"])

        if choice == "1":
            rows = crud.get_all_professors()
            print_table("All Professors", rows,
                        ["professor_id","first_name","last_name",
                         "email","designation","department_code","hire_date"])

        elif choice == "2":
            pid = IntPrompt.ask("  Professor ID")
            row = crud.get_professor(pid)
            print_table(f"Professor {pid}", [row] if row else [])

        elif choice == "3":
            first  = Prompt.ask("  First name")
            last   = Prompt.ask("  Last name")
            email  = Prompt.ask("  Email")
            did    = IntPrompt.ask("  Department ID")
            desig  = Prompt.ask("  Designation", default="Assistant Professor")
            row    = crud.create_professor(first, last, email, did,
                                           designation=desig)
            console.print(f"\n  [green]Created professor ID {row['professor_id']}[/green]\n")

        elif choice == "4":
            pid   = IntPrompt.ask("  Professor ID to update")
            desig = Prompt.ask("  New designation (blank to skip)", default="")
            kw    = {}
            if desig: kw["designation"] = desig
            n = crud.update_professor(pid, **kw)
            console.print(f"\n  [green]{n} row(s) updated.[/green]\n")

        elif choice == "0":
            break


# ── COURSES ──────────────────────────────────────────────────

def menu_courses():
    while True:
        print_header("Courses")
        console.print("  [1] List all courses")
        console.print("  [2] View course by ID")
        console.print("  [3] Add new course")
        console.print("  [4] View students in a course")
        console.print("  [0] Back\n")

        choice = Prompt.ask("  Choose", choices=["0","1","2","3","4"])

        if choice == "1":
            rows = crud.get_all_courses()
            print_table("All Courses", rows,
                        ["course_id","code","title","credits","semester",
                         "professor_name","enrolled_count","max_seats"])

        elif choice == "2":
            cid = IntPrompt.ask("  Course ID")
            row = crud.get_course(cid)
            print_table(f"Course {cid}", [row] if row else [])

        elif choice == "3":
            title  = Prompt.ask("  Course title")
            code   = Prompt.ask("  Course code (e.g. CS401)").upper()
            cred   = IntPrompt.ask("  Credits (1-6)")
            sem    = Prompt.ask("  Semester (e.g. Fall 2025)")
            did    = IntPrompt.ask("  Department ID")
            pid    = IntPrompt.ask("  Professor ID (0 = unassigned)")
            row    = crud.create_course(title, code, cred, sem, did,
                                        professor_id=pid or None)
            console.print(f"\n  [green]Created course ID {row['course_id']}[/green]\n")

        elif choice == "4":
            cid  = IntPrompt.ask("  Course ID")
            rows = crud.get_course_enrollments(cid)
            print_table(f"Students in Course {cid}", rows,
                        ["student_name","student_email",
                         "department_name","grade","status","enrolled_on"])

        elif choice == "0":
            break


# ── ENROLLMENTS ──────────────────────────────────────────────

def menu_enrollments():
    while True:
        print_header("Enrollments")
        console.print("  [1] View enrollments for a student")
        console.print("  [2] Enroll a student in a course")
        console.print("  [3] Update a grade")
        console.print("  [4] Drop an enrollment")
        console.print("  [0] Back\n")

        choice = Prompt.ask("  Choose", choices=["0","1","2","3","4"])

        if choice == "1":
            sid  = IntPrompt.ask("  Student ID")
            rows = crud.get_student_enrollments(sid)
            print_table(f"Enrollments — Student {sid}", rows,
                        ["course_code","course_title","credits",
                         "semester","grade","status","professor_name"])

        elif choice == "2":
            sid = IntPrompt.ask("  Student ID")
            cid = IntPrompt.ask("  Course ID")
            try:
                row = crud.enroll_student(sid, cid)
                console.print(f"\n  [green]Enrolled! Enrollment ID {row['enrollment_id']}[/green]\n")
            except Exception as e:
                console.print(f"\n  [red]Error: {e}[/red]\n")

        elif choice == "3":
            sid   = IntPrompt.ask("  Student ID")
            cid   = IntPrompt.ask("  Course ID")
            grade = float(Prompt.ask("  Grade (0.00 – 10.00)"))
            n     = crud.update_grade(sid, cid, grade)
            console.print(f"\n  [green]{n} row(s) updated. GPA auto-recalculated by trigger.[/green]\n")

        elif choice == "4":
            sid = IntPrompt.ask("  Student ID")
            cid = IntPrompt.ask("  Course ID")
            n   = crud.drop_enrollment(sid, cid)
            console.print(f"\n  [green]{n} enrollment(s) marked as dropped.[/green]\n")

        elif choice == "0":
            break


# ── REPORTS ──────────────────────────────────────────────────

def menu_reports():
    while True:
        print_header("Reports & Analytics")
        console.print("  [1] GPA leaderboard (all students)")
        console.print("  [2] Top student per department")
        console.print("  [3] Course popularity ranking")
        console.print("  [4] Cross-department enrollments")
        console.print("  [5] Ungraded enrollments")
        console.print("  [6] Department summary")
        console.print("  [7] Running GPA for a student")
        console.print("  [8] Recent audit log")
        console.print("  [0] Back\n")

        choice = Prompt.ask("  Choose",
                            choices=["0","1","2","3","4","5","6","7","8"])

        if choice == "1":
            rows = queries.gpa_report()
            print_table("GPA Leaderboard", rows,
                        ["overall_rank","student_name","dept_code","gpa","dept_rank"])

        elif choice == "2":
            rows = queries.top_students_per_department()
            print_table("Top Student per Department", rows,
                        ["dept_code","student_name","gpa","email"])

        elif choice == "3":
            rows = queries.course_popularity_report()
            print_table("Course Popularity", rows,
                        ["popularity_rank","course_code","title",
                         "total_enrolled","max_seats","fill_pct","avg_grade"])

        elif choice == "4":
            rows = queries.cross_department_enrollments()
            print_table("Cross-Department Enrollments", rows,
                        ["student_name","student_dept","course_code",
                         "course_title","course_dept","grade","status"])

        elif choice == "5":
            rows = queries.ungraded_enrollments()
            print_table("Ungraded Enrollments", rows,
                        ["student_name","dept_code","course_code",
                         "course_title","enrolled_on","status"])

        elif choice == "6":
            rows = queries.department_summary()
            print_table("Department Summary", rows,
                        ["code","department_name","student_count",
                         "professor_count","course_count","avg_gpa"])

        elif choice == "7":
            sid  = IntPrompt.ask("  Student ID")
            rows = queries.running_gpa(sid)
            print_table(f"Running GPA — Student {sid}", rows,
                        ["course_code","title","grade",
                         "enrolled_on","running_avg_grade"])

        elif choice == "8":
            rows = queries.recent_audit_log(20)
            print_table("Recent Audit Log", rows,
                        ["log_id","table_name","operation",
                         "record_id","changed_at","details"])

        elif choice == "0":
            break


# =============================================================
#  MAIN MENU
# =============================================================

def main():
    console.clear()
    console.print(Panel.fit(
        "[bold white]University Management System[/bold white]\n"
        "[dim]Python + PostgreSQL[/dim]",
        style="bold blue", padding=(1, 4)
    ))
    console.print()

    while True:
        console.print("  [1] Departments")
        console.print("  [2] Students")
        console.print("  [3] Professors")
        console.print("  [4] Courses")
        console.print("  [5] Enrollments")
        console.print("  [6] Reports & Analytics")
        console.print("  [0] Exit\n")

        choice = Prompt.ask("  Choose", choices=["0","1","2","3","4","5","6"])

        if   choice == "1": menu_departments()
        elif choice == "2": menu_students()
        elif choice == "3": menu_professors()
        elif choice == "4": menu_courses()
        elif choice == "5": menu_enrollments()
        elif choice == "6": menu_reports()
        elif choice == "0":
            console.print("\n  [dim]Goodbye![/dim]\n")
            break

        console.clear()


if __name__ == "__main__":
    main()