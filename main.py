import tkinter as tk
from tkinter import ttk, messagebox
import csv
import math
import os
import tempfile


# =========================================================
# STUDENT PERFORMANCE ANALYZER
# Version: 1.0
# =========================================================

APP_TITLE = "Student Performance Analyzer"
WINDOW_SIZE = "1100x700"

SUBJECTS = [
    "Mathematics",
    "Physics",
    "Basic Electrical & Electronics",
    "Basic Mechanical & Civil",
    "Programming"
]

DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
CSV_FILE = os.path.join(DATA_FOLDER, "students.csv")

COLUMNS = [
    "Name",
    "Roll No",
    "Mathematics",
    "Physics",
    "Basic Electrical & Electronics",
    "Basic Mechanical & Civil",
    "Programming"
]


# =========================================================
# FILE MANAGEMENT
# =========================================================

def create_data_file():
    os.makedirs(DATA_FOLDER, exist_ok=True)

    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=COLUMNS)
            writer.writeheader()


def load_students():
    """Load student records and fail clearly when the CSV schema is damaged."""
    create_data_file()

    students = []

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames

        if headers is None:
            raise ValueError("Student CSV is empty or missing its header row.")

        if len(headers) != len(set(headers)):
            raise ValueError("Student CSV contains duplicate column names.")

        missing_headers = [column for column in COLUMNS if column not in headers]
        if missing_headers:
            raise ValueError(
                "Student CSV is missing required columns: "
                + ", ".join(missing_headers)
            )

        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(
                    f"Student CSV row {line_number} contains more values than headers."
                )

            missing_values = [column for column in COLUMNS if row.get(column) is None]
            if missing_values:
                raise ValueError(
                    f"Student CSV row {line_number} is missing values for: "
                    + ", ".join(missing_values)
                )

            students.append({column: row[column] for column in COLUMNS})

    return students


def save_students(students):
    """Replace the CSV only after the complete new file has been written."""
    os.makedirs(DATA_FOLDER, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", dir=DATA_FOLDER, newline="", encoding="utf-8",
            delete=False
        ) as file:
            temporary = file.name
            writer = csv.DictWriter(file, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(students)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, CSV_FILE)
    finally:
        if temporary is not None and os.path.exists(temporary):
            os.unlink(temporary)


# =========================================================
# CALCULATIONS