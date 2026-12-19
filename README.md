# Student Performance Analyzer

A Python-based Student Performance Analyzer built with Tkinter GUI.

This application helps manage student records, analyze academic performance, calculate grades, and generate useful performance reports through a simple and user-friendly interface.

## 📌 Project Overview

The Student Performance Analyzer is a desktop application developed using Python and Tkinter.

It allows users to:

- Add student records
- View all students
- Search students
- Edit student information
- Delete student records
- Calculate grades and pass/fail status
- View student rankings
- Generate individual student reports
- Analyze overall class performance
- View grade distribution
- Store student data in CSV format
## ✨ Features

### 👨‍🎓 Student Management
- Add new student records
- View all student records
- Search students by name or roll number
- Edit student information
- Delete student records
- Duplicate roll number validation

### 📊 Performance Analysis
- Calculate total marks
- Calculate average marks
- Calculate percentage
- Automatically assign grades
- Determine Pass/Fail status
- Identify highest and lowest performing subjects
- Generate performance remarks

### 🏆 Ranking System
- Rank students based on performance
- Identify top-performing students
- View class performance statistics

### 📄 Student Reports
- Generate individual student performance reports
- Display subject-wise marks
- Show grade and percentage
- Show Pass/Fail status
- Display performance summary

### 📈 Dashboard
- Total number of students
- Class average
- Overall pass percentage
- Top performer
- Grade distribution
## 🛠️ Technologies Used

- **Python 3**
- **Tkinter** – Graphical User Interface
- **CSV** – Student data storage
- **Git & GitHub** – Version control and project hosting

## 📂 Project Structure

```text
Student-Performance-Analyzer/
│
├── main.py
├── data/
│   └── students.csv
├── .gitignore
└── README.md
```

## Data and privacy
Records are saved to `data/students.csv`, which Git ignores. Do not commit real student data. To try the app with made-up records, copy `data/students.example.csv` to `data/students.csv`.

## Tests
```bash
pip install "pytest>=9.0.3,<10"
python -m pytest -q
```
