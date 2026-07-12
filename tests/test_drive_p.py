"""Tests for drive_p.driveBase."""

from __future__ import annotations

from unittest.mock import patch

import psycopg2 as ps

from drive_p import driveBase


class TestDriveBase:
    def test_create_connects_and_sets_isolation(self, vk_session_mocks, db_connection_mocks):
        db = driveBase()
        db_connection_mocks["connect"].assert_called_once_with(
            database=driveBase.database,
            user=driveBase.user,
            password=driveBase.passwd,
            host=driveBase.host,
            port=driveBase.port,
        )
        db_connection_mocks["conn"].set_isolation_level.assert_called_once_with(driveBase.ISOLEVEL)
        assert db.conn is db_connection_mocks["conn"]

    def test_create_uses_environment_database_config(
        self,
        vk_session_mocks,
        db_connection_mocks,
        monkeypatch,
    ):
        monkeypatch.setenv("POSTGRES_DB", "env_db")
        monkeypatch.setenv("POSTGRES_USER", "env_user")
        monkeypatch.setenv("POSTGRES_PASSWORD", "env_password")
        monkeypatch.setenv("POSTGRES_HOST", "env_host")
        monkeypatch.setenv("POSTGRES_PORT", "6543")

        driveBase()

        db_connection_mocks["connect"].assert_called_once_with(
            database="env_db",
            user="env_user",
            password="env_password",
            host="env_host",
            port="6543",
        )

    def test_create_logs_database_error(self, vk_session_mocks, caplog):
        with (
            patch("drive_p.ps.connect", side_effect=ps.DatabaseError("boom")),
            caplog.at_level("WARNING", logger="drive_p:"),
        ):
            db = driveBase()
        assert db.conn is None
        assert "error creating database" in caplog.text

    def test_insert_date_commits(self, vk_session_mocks, db_connection_mocks):
        db = driveBase()
        db.insertDate("INSERT INTO t VALUES (%s)", (1,))
        db_connection_mocks["cursor"].execute.assert_called_once_with(
            "INSERT INTO t VALUES (%s)",
            (1,),
        )
        db_connection_mocks["conn"].commit.assert_called_once()

    def test_insert_date_logs_on_error(self, vk_session_mocks, db_connection_mocks, caplog):
        db = driveBase()
        db_connection_mocks["cursor"].execute.side_effect = ps.DatabaseError("fail")
        with caplog.at_level("WARNING", logger="drive_p:"):
            db.insertDate("INSERT INTO t VALUES (%s)", (1,))
        assert "error insert database" in caplog.text
        db_connection_mocks["conn"].commit.assert_not_called()

    def test_select_date_returns_rows(self, vk_session_mocks, db_connection_mocks):
        db = driveBase()
        db_connection_mocks["cursor"].fetchall.return_value = [(1, "a")]
        rows = db.selectDate("SELECT 1")
        assert rows == [(1, "a")]
        db_connection_mocks["cursor"].execute.assert_called_once_with("SELECT 1")

    def test_select_date_logs_on_error(self, vk_session_mocks, db_connection_mocks, caplog):
        db = driveBase()
        db_connection_mocks["cursor"].execute.side_effect = ps.DatabaseError("nope")
        with caplog.at_level("WARNING", logger="drive_p:"):
            result = db.selectDate("SELECT 1")
        assert result is None
        assert "Error selectDate" in caplog.text

    def test_del_closes_connection(self, vk_session_mocks, db_connection_mocks):
        db = driveBase()
        conn = db_connection_mocks["conn"]
        db.__del__()
        conn.close.assert_called_once()

    def test_del_skips_when_no_connection(self, vk_session_mocks):
        with patch("drive_p.ps.connect", side_effect=ps.DatabaseError("offline")):
            db = driveBase()
        db.__del__()  # should not raise
