import csv

import pytest

import main


def write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        writer.writerows(rows)


def configure_data_path(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DATA_FOLDER", str(tmp_path))
    monkeypatch.setattr(main, "CSV_FILE", str(tmp_path / "students.csv"))


def valid_row():
    return ["Asha", "R-01", "80", "75", "90", "70", "85"]


def test_load_students_accepts_valid_csv_and_ignores_extra_columns(monkeypatch, tmp_path):
    configure_data_path(monkeypatch, tmp_path)
    write_csv(main.CSV_FILE, main.COLUMNS + ["Notes"], [valid_row() + ["sample"]])

    students = main.load_students()

    assert len(students) == 1
    assert list(students[0]) == main.COLUMNS
    assert students[0]["Name"] == "Asha"


def test_load_students_rejects_missing_required_headers(monkeypatch, tmp_path):
    configure_data_path(monkeypatch, tmp_path)
    write_csv(main.CSV_FILE, main.COLUMNS[:-1], [valid_row()[:-1]])

    with pytest.raises(ValueError, match="missing required columns: Programming"):
        main.load_students()


def test_load_students_rejects_duplicate_headers(monkeypatch, tmp_path):
    configure_data_path(monkeypatch, tmp_path)
    headers = main.COLUMNS[:-1] + ["Mathematics"]

    write_csv(main.CSV_FILE, headers, [valid_row()])

    with pytest.raises(ValueError, match="duplicate column names"):
        main.load_students()


def test_load_students_rejects_rows_with_extra_values(monkeypatch, tmp_path):
    configure_data_path(monkeypatch, tmp_path)
    write_csv(main.CSV_FILE, main.COLUMNS, [valid_row() + ["unexpected"]])

    with pytest.raises(ValueError, match="row 2 contains more values than headers"):
        main.load_students()


def test_load_students_rejects_rows_with_missing_values(monkeypatch, tmp_path):
    configure_data_path(monkeypatch, tmp_path)
    write_csv(main.CSV_FILE, main.COLUMNS, [valid_row()[:-1]])

    with pytest.raises(ValueError, match="row 2 is missing values for: Programming"):
        main.load_students()

def test_load_students_rejects_empty_csv_file(monkeypatch, tmp_path):
    configure_data_path(monkeypatch, tmp_path)
    open(main.CSV_FILE, "w", encoding="utf-8").close()

    with pytest.raises(ValueError, match="empty or missing its header row"):
        main.load_students()
