"""Tests for building a MySQL connection from individual settings."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from tap_mysql.tap import TapMySQL


@pytest.mark.parametrize("database", [None, "analytics"])
def test_connector_accepts_optional_database(database: str | None) -> None:
    """Allow connecting without selecting a default database."""
    config = {
        "host": "mysql.example",
        "user": "reader",
        "password": "test-password",
    }
    if database is not None:
        config["database"] = database

    expected_url = "mysql+pymysql://reader:test-password@mysql.example:3306"
    if database is not None:
        expected_url += f"/{database}"

    with patch("tap_mysql.tap.MySQLConnector") as connector:
        tap = TapMySQL(config=config)
        connector.assert_called_once_with(
            config=dict(tap.config),
            sqlalchemy_url=expected_url,
        )
