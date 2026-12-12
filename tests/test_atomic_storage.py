import pytest
import main


@pytest.fixture
def storage(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DATA_FOLDER", str(tmp_path))
    monkeypatch.setattr(main, "CSV_FILE", str(tmp_path / "students.csv"))
    return tmp_path


def test_roundtrip(storage):
    row = dict.fromkeys(main.COLUMNS, "80")
    main.save_students([row])
    assert main.load_students() == [row]
    assert list(storage.iterdir()) == [storage / "students.csv"]


def test_failed_write_preserves_existing_data(storage):
    row = dict.fromkeys(main.COLUMNS, "80")
    main.save_students([row])
    before = (storage / "students.csv").read_bytes()
    with pytest.raises(ValueError):
        main.save_students([row, {"unexpected": "field"}])
    assert (storage / "students.csv").read_bytes() == before
    assert list(storage.iterdir()) == [storage / "students.csv"]
