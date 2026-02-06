import csv
import os

import pytest

from calculator_app.persistence import Persistence


@pytest.fixture
def temp_db(tmp_path):
    db_file = tmp_path / "test_calculator.db"
    return str(db_file)


@pytest.fixture
def persistence(temp_db):
    return Persistence(db_path=temp_db)


def test_init_db(temp_db):
    Persistence(db_path=temp_db)
    assert os.path.exists(temp_db)


def test_save_and_get_history(persistence):
    persistence.save_history(10, "+", 20, 30)
    history = persistence.get_history()
    assert len(history) == 1
    assert history[0]["operand1"] == 10.0
    assert history[0]["operation"] == "+"
    assert history[0]["operand2"] == 20.0
    assert history[0]["result"] == 30.0
    assert "timestamp" in history[0]


def test_history_limit(persistence):
    for i in range(60):
        persistence.save_history(i, "+", 1, i + 1)

    history = persistence.get_history(limit=50)
    assert len(history) == 50
    # Should be in descending order of ID
    assert history[0]["operand1"] == 59.0


def test_export_to_csv(persistence, tmp_path):
    persistence.save_history(5, "*", 5, 25)
    csv_path = tmp_path / "export.csv"

    success = persistence.export_to_csv(str(csv_path))
    assert success
    assert os.path.exists(csv_path)

    with open(csv_path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["result"] == "25.0"


def test_export_empty_history(persistence, tmp_path):
    csv_path = tmp_path / "empty.csv"
    success = persistence.export_to_csv(str(csv_path))
    assert not success
    assert not os.path.exists(csv_path)
