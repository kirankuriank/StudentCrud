
import pytest
import psycopg2
import database


def test_database_connection_error(monkeypatch, caplog):

    def mock_get_connection():
        raise psycopg2.OperationalError(
            "Simulated database connection failure"
        )

    monkeypatch.setattr(
        database,
        "getConnection",
        mock_get_connection
    )

    with pytest.raises(psycopg2.OperationalError):
        database.fetchAllStudents()

    assert "Failed to fetch student records" in caplog.text
