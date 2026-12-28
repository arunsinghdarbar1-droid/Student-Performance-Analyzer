# Student Performance Analyzer

[![Tests](https://github.com/arunsinghdarbar1-droid/Student-Performance-Analyzer/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/arunsinghdarbar1-droid/Student-Performance-Analyzer/actions/workflows/tests.yml)

A Python-based desktop application for managing student records and reviewing academic performance through a Tkinter GUI. It stores records in CSV format and calculates grades, pass/fail status, rankings and class-level summaries.

## Architecture

```mermaid
flowchart TD
    A[ Tkinter UI ] --> B[Input validation]
    B --> C[Student records]
    C --> D[CSV storage]
    C --> E[Result calculation]
    E --> F[Grades and pass/fail]
    E --> G[Ranking and dashboard]
    E --> H[Individual reports]
    D --> I[Atomic file replacement]
```

- **UI:** Tkinter screens for adding, editing, searching, ranking and reporting.
- **Validation:** Roll-number checks and mark validation (finite values from 0 to 100).
- **Calculation:** Subject totals, percentage, grade, pass/fail, highest/lowest subject and remarks.
- **Storage:** CSV records; writes use a temporary file and atomic replacement so a failed write does not partially overwrite the existing file.

## Features

### Student management
- Add, view, search, edit and delete student records.
- Reject duplicate roll numbers.
- Validate marks before saving.

### Performance analysis
- Calculate total marks and percentage.
- Assign grades and determine pass/fail status.
- Identify highest and lowest scoring subjects.
- View class average, pass rate, top performer and grade distribution.

### Reports and ranking
- Generate individual subject-wise reports.
- Rank students by percentage.

## Run locally

1. Install Python 3.10 or later.
2. Clone the repository and open its folder.
3. Start the application:

```bash
python main.py
```

For sample data, copy `data/students.example.csv` to `data/students.csv`. The application creates an empty CSV file if one does not exist.

## Tests

Install the test dependency and run the suite:

```bash
python -m pip install "pytest>=9.0.3,<10"
python -m pytest -q
```

GitHub Actions runs the tests on pull requests and pushes to `main`. The suite covers mark boundaries and invalid values, CSV round-tripping, and preservation of existing data when a write fails. The tests do not require a display server.

## Data and privacy

Records are stored locally in `data/students.csv`, which is ignored by Git. Do not commit real student records. Use the synthetic example file for demonstrations and testing.
