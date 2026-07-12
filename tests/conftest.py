"""Shared fixtures: mock VK and PostgreSQL so unit tests stay offline."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def vk_session_mocks():
    """Patch vk.AuthSession / vk.API used by genTable.vk_start()."""
    with (
        patch("vk_pars.vk.AuthSession") as auth_session,
        patch("vk_pars.vk.API") as api_cls,
    ):
        api = MagicMock()
        api_cls.return_value = api
        yield {"AuthSession": auth_session, "API": api_cls, "api": api}


@pytest.fixture
def sample_vk_users():
    return {
        "items": [
            {"first_name": "Иван", "last_name": "Ивановский"},
            {"first_name": "Ан", "last_name": "Петров"},  # filtered: first_name too short
            {"first_name": "Мария", "last_name": "Сидорова"},
            {"first_name": "Олег", "last_name": "Ким"},  # filtered: last_name too short
        ]
    }


@pytest.fixture
def db_connection_mocks():
    """Patch psycopg2.connect for driveBase.create()."""
    with patch("drive_p.ps.connect") as connect:
        conn = MagicMock()
        cursor = MagicMock()
        connect.return_value = conn
        conn.cursor.return_value = cursor
        yield {"connect": connect, "conn": conn, "cursor": cursor}
