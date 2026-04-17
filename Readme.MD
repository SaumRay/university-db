# University Management System
> A portfolio-grade SQL project built with **Python + PostgreSQL** demonstrating real-world database design, CRUD operations, advanced queries, triggers, and a rich CLI interface.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-336791?logo=postgresql&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Demo

### Main menu
![CLI Home](assets/cli_home.png)

### GPA leaderboard (window functions)
![GPA Leaderboard](assets/gpa_leaderboard.png)

### Top student per department (CTE + RANK)
![Top Student Per Department](assets/top_student_per_dept.png)

### Professors list
![Professors](assets/list_of_professors.png)

### Audit log (trigger output)
![Audit Log](assets/recent_audit_log.png)

---

## Features

- Full **CRUD** operations across 6 tables
- **Joins** — multi-table queries across students, courses, enrollments, departments
- **Views** — `student_transcript` and `course_stats` for reusable reporting
- **Indexes** — B-tree and composite indexes with `EXPLAIN ANALYZE` proof of speedup
- **Transactions** — atomic enrollment with rollback on conflict
- **Triggers** — auto GPA recalculation + full audit log on every enrollment change
- **CTEs** — top student per department using `WITH ... RANK()`
- **Window functions** — `RANK()`, `AVG() OVER`, running GPA over time
- **Rich CLI** — interactive terminal app with beautiful formatted tables

---

## SQL Concepts Covered

| Concept | Where used |
|---|---|
| DDL (CREATE, DROP, ALTER) | `sql/schema.sql` |
| DML (INSERT, UPDATE, DELETE) | `src/crud.py` |
| Foreign keys + constraints | `sql/schema.sql` |
| INNER / LEFT JOIN | `src/crud.py`, `src/queries.py` |
| GROUP BY + HAVING | `src/queries.py` |
| Aggregate functions (AVG, COUNT, MAX) | `sql/views.sql` |
| CREATE VIEW | `sql/views.sql` |
| CREATE INDEX | `sql/indexes.sql` |
| EXPLAIN ANALYZE | `sql/indexes.sql` (comments) |
| Transactions (BEGIN / COMMIT / ROLLBACK) | `src/crud.py` |
| Triggers + PL/pgSQL functions | `sql/triggers.sql` |
| CTEs (WITH clause) | `src/queries.py` |
| Window functions (RANK, AVG OVER) | `src/queries.py` |
| Subqueries | `src/queries.py` |
| Parameterized queries | All Python files |

---

## Project Structure

```
university-db/
├── assets/                  # Screenshots for README
├── sql/
│   ├── schema.sql           # Table definitions
│   ├── views.sql            # student_transcript + course_stats views
│   ├── indexes.sql          # B-tree + composite indexes
│   └── triggers.sql         # Auto GPA + audit log triggers
├── src/
│   ├── config.py            # DB connection (reads .env)
│   ├── crud.py              # Full CRUD for all tables
│   ├── queries.py           # Advanced joins, CTEs, window functions
│   ├── cli.py               # Interactive CLI app (rich)
│   └── seed_data.py         # Populates DB with realistic data
├── .env.example             # Safe credentials template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Database Schema

```
departments
    └── students        (department_id FK)
    └── professors      (department_id FK)
    └── courses         (department_id FK)
            └── enrollments   (student_id FK, course_id FK)
                    └── audit_log   (populated by trigger)
```

### Tables

| Table | Description |
|---|---|
| `departments` | Top-level entity — CSE, ECE, DSAI etc. |
| `students` | 15 students across 5 departments |
| `professors` | 8 professors with designations |
| `courses` | 10 courses with seat limits and semester info |
| `enrollments` | Junction table — links students to courses with grades |
| `audit_log` | Auto-populated by triggers on every enrollment change |

---

## Setup

### Prerequisites
- Python 3.10+
- PostgreSQL 18+
- pip

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/university-db.git
cd university-db
```

### 2. Create and activate virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
```
Edit `.env` and fill in your PostgreSQL credentials:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=university_db
DB_USER=postgres
DB_PASSWORD=your_password_here
DB_URL=postgresql://postgres:your_password_here@localhost/university_db
```

### 5. Create the database
```bash
psql -U postgres -c "CREATE DATABASE university_db;"
```

### 6. Apply SQL files
```bash
psql -U postgres -d university_db -f sql/schema.sql
psql -U postgres -d university_db -f sql/views.sql
psql -U postgres -d university_db -f sql/indexes.sql
psql -U postgres -d university_db -f sql/triggers.sql
```

### 7. Seed the database
```bash
python src/seed_data.py --db postgresql
```

### 8. Launch the CLI
```bash
python src/cli.py
```

---

## Usage

Once the CLI is running, navigate using number keys:

```
[1] Departments     — list, add, update, delete
[2] Students        — list, search, transcript, manage
[3] Professors      — list, add, update
[4] Courses         — list, add, view enrollments
[5] Enrollments     — enroll, grade, drop
[6] Reports         — GPA leaderboard, cross-dept, audit log
```

### Test the trigger
Inside psql, update a grade and watch GPA auto-recalculate:
```sql
UPDATE enrollments SET grade = 9.80 WHERE student_id = 1 AND course_id = 7;
SELECT first_name, gpa FROM students WHERE student_id = 1;
SELECT * FROM audit_log ORDER BY changed_at DESC LIMIT 3;
```

---

## Requirements

```
psycopg2-binary
python-dotenv
rich
faker
```

Install all at once:
```bash
pip install -r requirements.txt
```

---

## License

MIT License — free to use, modify, and distribute.

---

## Author

Built as a portfolio project to demonstrate SQL + Python database skills.  
Feel free to fork, star, or reach out!