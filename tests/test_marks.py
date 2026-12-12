import os

import pytest

import main


@pytest.mark.parametrize("text,expected", [("0", 0), ("100", 100), ("72.5", 72.5)])
def test_valid_marks(text, expected):
    assert main.parse_mark(text) == expected


@pytest.mark.parametrize("text", ["nan", "inf", "-1", "100.1", "abc", ""])
def test_invalid_marks(text):
    with pytest.raises(ValueError):
        main.parse_mark(text)


def test_data_path_does_not_depend_on_working_directory():
    assert os.path.isabs(main.CSV_FILE)


def test_example_data_loads(monkeypatch):
    monkeypatch.setattr(main, "CSV_FILE", os.path.join(main.DATA_FOLDER, "students.example.csv"))
    results = [main.calculate_result(s)["result"] for s in main.load_students()]
    assert results == ["PASS", "PASS", "FAIL"]
