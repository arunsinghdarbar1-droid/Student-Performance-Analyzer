import pytest

import main


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("0", 0.0), ("40", 40.0), ("87.5", 87.5), ("100", 100.0)],
)
def test_parse_mark_accepts_finite_marks_in_range(raw, expected):
    assert main.parse_mark(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [None, "", "abc", "nan", "inf", "-inf", "-0.01", "100.01"],
)
def test_parse_mark_rejects_invalid_or_out_of_range_values(raw):
    with pytest.raises(ValueError):
        main.parse_mark(raw)


def make_student(*marks):
    return dict(zip(main.SUBJECTS, map(str, marks)))


def test_calculate_result_passes_when_every_subject_meets_minimum():
    result = main.calculate_result(make_student(40, 40, 40, 40, 40))

    assert result["total"] == 200
    assert result["percentage"] == 40
    assert result["grade"] == "D"
    assert result["result"] == "PASS"


def test_calculate_result_fails_if_one_subject_is_below_minimum():
    # A high overall average must not hide a failed subject.
    result = main.calculate_result(make_student(39, 100, 100, 100, 100))

    assert result["percentage"] == 87.8
    assert result["grade"] == "A"
    assert result["result"] == "FAIL"


def test_calculate_result_reports_first_subject_when_highest_marks_are_tied():
    result = main.calculate_result(make_student(95, 95, 80, 70, 60))

    assert result["highest"] == main.SUBJECTS[0]
    assert result["lowest"] == main.SUBJECTS[4]
