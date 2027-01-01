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
# =========================================================

def parse_mark(text):
    """Return a mark from 0 to 100, or raise ValueError for invalid input."""
    try:
        mark = float(text)
    except (TypeError, ValueError) as exc:
        # CSV rows can contain None for empty cells; keep all bad input on
        # the same validation path instead of leaking a TypeError to callers.
        raise ValueError(str(exc)) from exc
    if not math.isfinite(mark) or not 0 <= mark <= 100:
        raise ValueError("Marks must be between 0 and 100")
    return mark


def calculate_result(student):
    marks = []

    for subject in SUBJECTS:
        marks.append(parse_mark(student[subject]))

    total = sum(marks)
    percentage = total / len(SUBJECTS)

    if percentage >= 90:
        grade = "A+"
    elif percentage >= 80:
        grade = "A"
    elif percentage >= 70:
        grade = "B+"
    elif percentage >= 60:
        grade = "B"
    elif percentage >= 50:
        grade = "C"
    elif percentage >= 40:
        grade = "D"
    else:
        grade = "F"

    passed = all(mark >= 40 for mark in marks)

    result = "PASS" if passed else "FAIL"

    highest_subject = SUBJECTS[marks.index(max(marks))]
    lowest_subject = SUBJECTS[marks.index(min(marks))]

    if percentage >= 80:
        remark = "Excellent Performance"
    elif percentage >= 70:
        remark = "Very Good Performance"
    elif percentage >= 60:
        remark = "Good Performance"
    elif percentage >= 50:
        remark = "Average Performance"
    elif percentage >= 40:
        remark = "Needs Improvement"
    else:
        remark = "Poor Performance"

    return {
        "total": total,
        "percentage": percentage,
        "grade": grade,
        "result": result,
        "highest": highest_subject,
        "lowest": lowest_subject,
        "remark": remark
    }


# =========================================================
# MAIN APPLICATION
# =========================================================

class StudentPerformanceAnalyzer:

    def __init__(self, root):

        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(950, 600)

        self.students = load_students()

        self.selected_roll = None

        self.setup_style()
        self.create_layout()

        self.show_dashboard()

    # =====================================================
    # STYLE
    # =====================================================

    def setup_style(self):

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except:
            pass

        style.configure(
            "Treeview",
            rowheight=32,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold")
        )

        style.configure(
            "TButton",
            font=("Segoe UI", 10),
            padding=8
        )

        style.configure(
            "TLabel",
            font=("Segoe UI", 10)
        )

    # =====================================================
    # LAYOUT
    # =====================================================

    def create_layout(self):

        # Sidebar
        self.sidebar = tk.Frame(
            self.root,
            width=220,
            bg="#1f2937"
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        # Main area
        self.main_area = tk.Frame(
            self.root,
            bg="#f3f4f6"
        )

        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        # Logo / title
        title = tk.Label(
            self.sidebar,
            text="STUDENT\nANALYZER",
            font=("Segoe UI", 20, "bold"),
            bg="#1f2937",
            fg="white",
            justify="left"
        )

        title.pack(
            pady=(30, 40),
            padx=20,
            anchor="w"
        )

        # Navigation buttons
        self.create_sidebar_button(
            "🏠  Dashboard",
            self.show_dashboard
        )

        self.create_sidebar_button(
            "➕  Add Student",
            self.show_add_student
        )

        self.create_sidebar_button(
            "👥  Students",
            self.show_students
        )

        self.create_sidebar_button(
            "🏆  Ranking",
            self.show_ranking
        )

        self.create_sidebar_button(
            "🔍  Search",
            self.show_search
        )

        self.create_sidebar_button(
            "📊  Reports",
            self.show_reports
        )

        # Version
        version = tk.Label(
            self.sidebar,
            text="Version 1.0",
            font=("Segoe UI", 9),
            bg="#1f2937",
            fg="#9ca3af"
        )

        version.pack(
            side="bottom",
            pady=20
        )

    # =====================================================
    # SIDEBAR BUTTON
    # =====================================================

    def create_sidebar_button(self, text, command):

        button = tk.Button(
            self.sidebar,
            text=text,
            command=command,
            font=("Segoe UI", 11),
            bg="#1f2937",
            fg="white",
            activebackground="#374151",
            activeforeground="white",
            relief="flat",
            anchor="w",
            padx=20,
            pady=12,
            cursor="hand2"
        )

        button.pack(
            fill="x",
            padx=10,
            pady=2
        )

    # =====================================================
    # CLEAR MAIN AREA
    # =====================================================

    def clear_main(self):

        for widget in self.main_area.winfo_children():
            widget.destroy()

    # =====================================================
    # PAGE TITLE
    # =====================================================

    def page_title(self, title, subtitle=""):

        header = tk.Frame(
            self.main_area,
            bg="#f3f4f6"
        )

        header.pack(
            fill="x",
            padx=30,
            pady=(25, 15)
        )

        tk.Label(
            header,
            text=title,
            font=("Segoe UI", 24, "bold"),
            bg="#f3f4f6",
            fg="#111827"
        ).pack(anchor="w")

        if subtitle:
            tk.Label(
                header,
                text=subtitle,
                font=("Segoe UI", 10),
                bg="#f3f4f6",
                fg="#6b7280"
            ).pack(anchor="w", pady=(3, 0))

    # =====================================================
    # DASHBOARD
    # =====================================================

    def show_dashboard(self):

        self.clear_main()

        self.page_title(
            "Dashboard",
            "Student Performance Analyzer Overview"
        )

        total_students = len(self.students)

        if total_students > 0:

            percentages = []

            for student in self.students:
                result = calculate_result(student)
                percentages.append(result["percentage"])

            class_average = sum(percentages) / len(percentages)

            passed = sum(
                1
                for student in self.students
                if calculate_result(student)["result"] == "PASS"
            )

            pass_rate = (passed / total_students) * 100

            top_student = max(
                self.students,
                key=lambda x: calculate_result(x)["percentage"]
            )

            top_name = top_student["Name"]

        else:

            class_average = 0
            pass_rate = 0
            top_name = "No Data"

        # Cards
        cards_frame = tk.Frame(
            self.main_area,
            bg="#f3f4f6"
        )

        cards_frame.pack(
            fill="x",
            padx=30
        )

        self.create_card(
            cards_frame,
            "TOTAL STUDENTS",
            str(total_students),
            0
        )

        self.create_card(
            cards_frame,
            "CLASS AVERAGE",
            f"{class_average:.2f}%",
            1
        )

        self.create_card(
            cards_frame,
            "PASS RATE",
            f"{pass_rate:.1f}%",
            2
        )

        self.create_card(
            cards_frame,
            "TOP PERFORMER",
            top_name,
            3
        )

        # Quick actions
        actions = tk.Frame(
            self.main_area,
            bg="white",
            bd=1,
            relief="solid"
        )

        actions.pack(
            fill="x",
            padx=30,
            pady=30
        )

        tk.Label(
            actions,
            text="Quick Actions",
            font=("Segoe UI", 15, "bold"),
            bg="white",
            fg="#111827"
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 15)
        )

        button_frame = tk.Frame(
            actions,
            bg="white"
        )

        button_frame.pack(
            padx=20,
            pady=(0, 20),
            anchor="w"
        )

        ttk.Button(
            button_frame,
            text="➕ Add New Student",
            command=self.show_add_student
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame,
            text="👥 View Students",
            command=self.show_students
        ).pack(side="left", padx=10)

        ttk.Button(
            button_frame,
            text="🏆 View Ranking",
            command=self.show_ranking
        ).pack(side="left", padx=10)

    # =====================================================
    # DASHBOARD CARD
    # =====================================================

    def create_card(self, parent, title, value, column):

        card = tk.Frame(
            parent,
            bg="white",
            width=190,
            height=120,
            bd=1,
            relief="solid"
        )

        card.grid(
            row=0,
            column=column,
            padx=8,
            sticky="nsew"
        )

        parent.grid_columnconfigure(
            column,
            weight=1
        )

        card.grid_propagate(False)

        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 9, "bold"),
            bg="white",
            fg="#6b7280"
        ).pack(
            anchor="w",
            padx=15,
            pady=(18, 5)
        )

        tk.Label(
            card,
            text=value,
            font=("Segoe UI", 18, "bold"),
            bg="white",
            fg="#111827"
        ).pack(
            anchor="w",
            padx=15
        )

    # =====================================================
    # ADD STUDENT
    # =====================================================

    def show_add_student(self, student=None):

        self.clear_main()

        editing = student is not None

        title = "Edit Student" if editing else "Add Student"

        self.page_title(
            title,
            "Enter student information and marks"
        )

        form = tk.Frame(
            self.main_area,
            bg="white",
            bd=1,
            relief="solid"
        )

        form.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        # Variables
        self.name_var = tk.StringVar(
            value=student["Name"] if editing else ""
        )

        self.roll_var = tk.StringVar(
            value=student["Roll No"] if editing else ""
        )

        self.mark_vars = {}

        # Student details
        details = tk.Frame(
            form,
            bg="white"
        )

        details.pack(
            fill="x",
            padx=30,
            pady=25
        )

        tk.Label(
            details,
            text="Student Name",
            font=("Segoe UI", 10, "bold"),
            bg="white"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=(0, 20)
        )

        name_entry = ttk.Entry(
            details,
            textvariable=self.name_var,
            width=30
        )

        name_entry.grid(
            row=1,
            column=0,
            pady=(5, 15),
            padx=(0, 30)
        )

        tk.Label(
            details,
            text="Roll Number",
            font=("Segoe UI", 10, "bold"),
            bg="white"
        ).grid(
            row=0,
            column=1,
            sticky="w"
        )

        roll_entry = ttk.Entry(
            details,
            textvariable=self.roll_var,
            width=20
        )

        roll_entry.grid(
            row=1,
            column=1,
            pady=(5, 15)
        )

        # Marks heading
        tk.Label(
            form,
            text="Subject Marks",
            font=("Segoe UI", 15, "bold"),
            bg="white",
            fg="#111827"
        ).pack(
            anchor="w",
            padx=30,
            pady=(5, 15)
        )

        marks_frame = tk.Frame(
            form,
            bg="white"
        )

        marks_frame.pack(
            fill="x",
            padx=30
        )

        for i, subject in enumerate(SUBJECTS):

            var = tk.StringVar()

            if editing:
                var.set(student[subject])

            self.mark_vars[subject] = var

            tk.Label(
                marks_frame,
                text=subject,
                font=("Segoe UI", 10),
                bg="white"
            ).grid(
                row=i,
                column=0,
                sticky="w",
                pady=7
            )

            ttk.Entry(
                marks_frame,
                textvariable=var,
                width=15
            ).grid(
                row=i,
                column=1,
                padx=30,
                pady=7
            )

        # Buttons
        button_frame = tk.Frame(
            form,
            bg="white"
        )

        button_frame.pack(
            anchor="w",
            padx=30,
            pady=25
        )

        if editing:

            ttk.Button(
                button_frame,
                text="💾 Update Student",
                command=lambda: self.save_student(True)
            ).pack(
                side="left",
                padx=(0, 10)
            )

        else:

            ttk.Button(
                button_frame,
                text="➕ Add Student",
                command=lambda: self.save_student(False)
            ).pack(
                side="left",
                padx=(0, 10)
            )

        ttk.Button(
            button_frame,
            text="Clear",
            command=self.clear_form
        ).pack(
            side="left"
        )

    # =====================================================
    # SAVE STUDENT
    # =====================================================

    def save_student(self, editing=False):

        name = self.name_var.get().strip()
        roll = self.roll_var.get().strip()

        if not name:
            messagebox.showerror(
                "Invalid Input",
                "Please enter student name."
            )
            return

        if not roll:
            messagebox.showerror(
                "Invalid Input",
                "Please enter roll number."
            )
            return

        # Duplicate roll check
        for student in self.students:

            if student["Roll No"] == roll:

                if not editing or student["Roll No"] != self.selected_roll:

                    messagebox.showerror(
                        "Duplicate Roll Number",
                        "This roll number already exists."
                    )

                    return

        student_data = {
            "Name": name,
            "Roll No": roll
        }

        for subject in SUBJECTS:

            value = self.mark_vars[subject].get().strip()

            if not value:

                messagebox.showerror(
                    "Invalid Marks",
                    f"Please enter marks for {subject}."
                )

                return

            try:
                marks = parse_mark(value)

            except ValueError:

                messagebox.showerror(
                    "Invalid Marks",
                    f"Marks for {subject} must be a number between 0 and 100."
                )

                return

            student_data[subject] = str(marks)

        # Update
        if editing:

            for i, student in enumerate(self.students):

                if student["Roll No"] == self.selected_roll:

                    self.students[i] = student_data
                    break

            self.selected_roll = None

            save_students(self.students)

            messagebox.showinfo(
                "Success",
                "Student information updated successfully."
            )

        # Add
        else:

            self.students.append(student_data)

            save_students(self.students)

            messagebox.showinfo(
                "Success",
                "Student added successfully."
            )

        self.show_students()

    # =====================================================
    # CLEAR FORM
    # =====================================================

    def clear_form(self):

        self.name_var.set("")
        self.roll_var.set("")

        for var in self.mark_vars.values():
            var.set("")

    # =====================================================
    # VIEW STUDENTS
    # =====================================================

    def show_students(self):

        self.clear_main()

        self.page_title(
            "Students",
            "All registered students"
        )

        container = tk.Frame(
            self.main_area,
            bg="white",
            bd=1,
            relief="solid"
        )

        container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        columns = (
            "Rank",
            "Name",
            "Roll",
            "Total",
            "Percentage",
            "Grade",
            "Result"
        )

        tree = ttk.Treeview(
            container,
            columns=columns,
            show="headings"
        )

        headings = {
            "Rank": "Rank",
            "Name": "Student Name",
            "Roll": "Roll No",
            "Total": "Total",
            "Percentage": "Percentage",
            "Grade": "Grade",
            "Result": "Result"
        }

        for column in columns:

            tree.heading(
                column,
                text=headings[column]
            )

            tree.column(
                column,
                width=100,
                anchor="center"
            )

        tree.column(
            "Name",
            width=180,
            anchor="w"
        )

        ranked_students = sorted(
            self.students,
            key=lambda x: calculate_result(x)["percentage"],
            reverse=True
        )

        for rank, student in enumerate(
            ranked_students,
            start=1
        ):

            result = calculate_result(student)

            tree.insert(
                "",
                "end",
                values=(
                    rank,
                    student["Name"],
                    student["Roll No"],
                    f"{result['total']:.0f}/500",
                    f"{result['percentage']:.2f}%",
                    result["grade"],
                    result["result"]
                )
            )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(
            yscrollcommand=scrollbar.set
        )

        tree.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        scrollbar.pack(
            side="right",
            fill="y",
            pady=10
        )

        # Buttons
        buttons = tk.Frame(
            self.main_area,
            bg="#f3f4f6"
        )

        buttons.pack(
            fill="x",
            padx=30,
            pady=10
        )

        ttk.Button(
            buttons,
            text="➕ Add Student",
            command=self.show_add_student
        ).pack(
            side="left",
            padx=(0, 8)
        )

        ttk.Button(
            buttons,
            text="👁 View Report",
            command=lambda: self.view_selected_report(tree)
        ).pack(
            side="left",
            padx=8
        )

        ttk.Button(
            buttons,
            text="✏ Edit",
            command=lambda: self.edit_selected(tree)
        ).pack(
            side="left",
            padx=8
        )

        ttk.Button(
            buttons,
            text="🗑 Delete",
            command=lambda: self.delete_selected(tree)
        ).pack(
            side="left",
            padx=8
        )

    # =====================================================
    # GET SELECTED STUDENT
    # =====================================================

    def get_selected_student(self, tree):

        selection = tree.selection()

        if not selection:

            messagebox.showwarning(
                "No Selection",
                "Please select a student first."
            )

            return None

        values = tree.item(
            selection[0],
            "values"
        )

        roll = str(values[2])

        for student in self.students:

            if student["Roll No"] == roll:
                return student

        return None

    # =====================================================
    # VIEW REPORT
    # =====================================================

    def view_selected_report(self, tree):

        student = self.get_selected_student(tree)

        if student:
            self.show_report_window(student)

    # =====================================================
    # EDIT STUDENT
    # =====================================================

    def edit_selected(self, tree):

        student = self.get_selected_student(tree)

        if student:

            self.selected_roll = student["Roll No"]

            self.show_add_student(student)

    # =====================================================
    # DELETE STUDENT
    # =====================================================

    def delete_selected(self, tree):

        student = self.get_selected_student(tree)

        if not student:
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete {student['Name']}?"
        )

        if confirm:

            self.students = [
                s
                for s in self.students
                if s["Roll No"] != student["Roll No"]
            ]

            save_students(self.students)

            messagebox.showinfo(
                "Deleted",
                "Student deleted successfully."
            )

            self.show_students()

    # =====================================================
    # REPORT WINDOW
    # =====================================================

    def show_report_window(self, student):

        result = calculate_result(student)

        window = tk.Toplevel(self.root)

        window.title(
            f"Student Report - {student['Name']}"
        )

        window.geometry("600x650")

        window.configure(
            bg="#f3f4f6"
        )

        tk.Label(
            window,
            text="STUDENT PERFORMANCE REPORT",
            font=("Segoe UI", 18, "bold"),
            bg="#f3f4f6",
            fg="#111827"
        ).pack(
            pady=(25, 5)
        )

        tk.Label(
            window,
            text=f"{student['Name']}  |  Roll No: {student['Roll No']}",
            font=("Segoe UI", 11),
            bg="#f3f4f6",
            fg="#6b7280"
        ).pack(
            pady=(0, 20)
        )

        report = tk.Frame(
            window,
            bg="white",
            bd=1,
            relief="solid"
        )

        report.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        row = 0

        for subject in SUBJECTS:

            tk.Label(
                report,
                text=subject,
                font=("Segoe UI", 10),
                bg="white"
            ).grid(
                row=row,
                column=0,
                sticky="w",
                padx=25,
                pady=10
            )

            tk.Label(
                report,
                text=f"{student[subject]} / 100",
                font=("Segoe UI", 10, "bold"),
                bg="white"
            ).grid(
                row=row,
                column=1,
                sticky="e",
                padx=25
            )

            row += 1

        # Separator
        ttk.Separator(
            report,
            orient="horizontal"
        ).grid(
            row=row,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=10
        )

        row += 1

        details = [
            ("Total Marks", f"{result['total']:.0f} / 500"),
            ("Percentage", f"{result['percentage']:.2f}%"),
            ("Grade", result["grade"]),
            ("Result", result["result"]),
            ("Highest Subject", result["highest"]),
            ("Lowest Subject", result["lowest"]),
            ("Remark", result["remark"])
        ]

        for label, value in details:

            tk.Label(
                report,
                text=label,
                font=("Segoe UI", 10, "bold"),
                bg="white"
            ).grid(
                row=row,
                column=0,
                sticky="w",
                padx=25,
                pady=7
            )

            tk.Label(
                report,
                text=value,
                font=("Segoe UI", 10),
                bg="white"
            ).grid(
                row=row,
                column=1,
                sticky="e",
                padx=25
            )

            row += 1

    # =====================================================
    # RANKING
    # =====================================================

    def show_ranking(self):

        self.clear_main()

        self.page_title(
            "Student Ranking",
            "Students ranked according to percentage"
        )

        if not self.students:

            tk.Label(
                self.main_area,
                text="No students available.",
                font=("Segoe UI", 14),
                bg="#f3f4f6",
                fg="#6b7280"
            ).pack(pady=50)

            return

        container = tk.Frame(
            self.main_area,
            bg="white",
            bd=1,
            relief="solid"
        )

        container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        columns = (
            "Rank",
            "Name",
            "Roll",
            "Percentage",
            "Grade",
            "Result"
        )

        tree = ttk.Treeview(
            container,
            columns=columns,
            show="headings"
        )

        for column in columns:

            tree.heading(
                column,
                text=column
            )

            tree.column(
                column,
                width=150,
                anchor="center"
            )

        ranked_students = sorted(
            self.students,
            key=lambda x: calculate_result(x)["percentage"],
            reverse=True
        )

        for rank, student in enumerate(
            ranked_students,
            start=1
        ):

            result = calculate_result(student)

            tree.insert(
                "",
                "end",
                values=(
                    rank,
                    student["Name"],
                    student["Roll No"],
                    f"{result['percentage']:.2f}%",
                    result["grade"],
                    result["result"]
                )
            )

        tree.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

    # =====================================================
    # SEARCH
    # =====================================================

    def show_search(self):

        self.clear_main()

        self.page_title(
            "Search Student",
            "Search by student name or roll number"
        )

        search_frame = tk.Frame(
            self.main_area,
            bg="white",
            bd=1,
            relief="solid"
        )

        search_frame.pack(
            fill="x",
            padx=30,
            pady=10
        )

        self.search_var = tk.StringVar()

        ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=40
        ).pack(
            side="left",
            padx=20,
            pady=20
        )

        ttk.Button(
            search_frame,
            text="🔍 Search",
            command=self.perform_search
        ).pack(
            side="left"
        )

        ttk.Button(
            search_frame,
            text="Clear",
            command=self.clear_search
        ).pack(
            side="left",
            padx=10
        )

        self.search_tree = ttk.Treeview(
            self.main_area,
            columns=(
                "Name",
                "Roll",
                "Percentage",
                "Grade",
                "Result"
            ),
            show="headings"
        )

        for column in (
            "Name",
            "Roll",
            "Percentage",
            "Grade",
            "Result"
        ):

            self.search_tree.heading(
                column,
                text=column
            )

            self.search_tree.column(
                column,
                width=160,
                anchor="center"
            )

        self.search_tree.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

    # =====================================================
    # PERFORM SEARCH
    # =====================================================

    def perform_search(self):

        query = self.search_var.get().strip().lower()

        for item in self.search_tree.get_children():
            self.search_tree.delete(item)

        if not query:
            return

        for student in self.students:

            if (
                query in student["Name"].lower()
                or query in student["Roll No"].lower()
            ):

                result = calculate_result(student)

                self.search_tree.insert(
                    "",
                    "end",
                    values=(
                        student["Name"],
                        student["Roll No"],
                        f"{result['percentage']:.2f}%",
                        result["grade"],
                        result["result"]
                    )
                )

    # =====================================================
    # CLEAR SEARCH
    # =====================================================

    def clear_search(self):

        self.search_var.set("")

        for item in self.search_tree.get_children():
            self.search_tree.delete(item)

    # =====================================================
    # REPORTS
    # =====================================================

    def show_reports(self):

        self.clear_main()

        self.page_title(
            "Reports",
            "Class performance summary"
        )

        total = len(self.students)

        if total == 0:

            tk.Label(
                self.main_area,
                text="No student data available.",
                font=("Segoe UI", 14),
                bg="#f3f4f6"
            ).pack(pady=50)

            return

        percentages = [
            calculate_result(s)["percentage"]
            for s in self.students
        ]

        average = sum(percentages) / total

        passed = sum(
            1
            for s in self.students
            if calculate_result(s)["result"] == "PASS"
        )

        failed = total - passed

        highest = max(percentages)
        lowest = min(percentages)

        report_frame = tk.Frame(
            self.main_area,
            bg="white",
            bd=1,
            relief="solid"
        )

        report_frame.pack(
            fill="x",
            padx=30,
            pady=10
        )

        report_data = [
            ("Total Students", total),
            ("Class Average", f"{average:.2f}%"),
            ("Passed Students", passed),
            ("Failed Students", failed),
            ("Highest Percentage", f"{highest:.2f}%"),
            ("Lowest Percentage", f"{lowest:.2f}%")
        ]

        for i, (label, value) in enumerate(report_data):

            row = i // 2
            col = i % 2

            box = tk.Frame(
                report_frame,
                bg="white"
            )

            box.grid(
                row=row,
                column=col,
                sticky="ew",
                padx=30,
                pady=20
            )

            report_frame.grid_columnconfigure(
                col,
                weight=1
            )

            tk.Label(
                box,
                text=label,
                font=("Segoe UI", 10),
                bg="white",
                fg="#6b7280"
            ).pack(anchor="w")

            tk.Label(
                box,
                text=str(value),
                font=("Segoe UI", 18, "bold"),
                bg="white",
                fg="#111827"
            ).pack(anchor="w")

        # Performance distribution
        distribution = tk.Frame(
            self.main_area,
            bg="white",
            bd=1,
            relief="solid"
        )

        distribution.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=15
        )

        tk.Label(
            distribution,
            text="Grade Distribution",
            font=("Segoe UI", 15, "bold"),
            bg="white"
        ).pack(
            anchor="w",
            padx=20,
            pady=15
        )

        grades = {}

        for student in self.students:

            grade = calculate_result(student)["grade"]

            grades[grade] = grades.get(
                grade,
                0
            ) + 1

        for grade in [
            "A+",
            "A",
            "B+",
            "B",
            "C",
            "D",
            "F"
        ]:

            count = grades.get(
                grade,
                0
            )

            tk.Label(
                distribution,
                text=f"Grade {grade}:  {count} student(s)",
                font=("Segoe UI", 11),
                bg="white"
            ).pack(
                anchor="w",
                padx=30,
                pady=4
            )


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    create_data_file()

    root = tk.Tk()

    app = StudentPerformanceAnalyzer(root)

    root.mainloop()