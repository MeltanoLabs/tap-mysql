"""Offline tests for the MySQL address forwarded through SSH."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from tap_mysql.tap import TapMySQL


@pytest.mark.parametrize(
    ("authority", "expected_port"), [("database", 3306), ("database:3307", 3307)]
)
def test_connector_forwards_to_mysql_port(authority: str, expected_port: int) -> None:
    """Use the MySQL default for a URL without an explicit database port."""
    config = {
        "sqlalchemy_url": f"mysql+pymysql://user:password@{authority}/schema",
        "ssh_tunnel": {
            "enable": True,
            "host": "bastion",
            "port": 2222,
            "username": "operator",
            "private_key": "configured-key",
        },
    }

    with (
        patch("tap_mysql.tap.MySQLConnector"),
        patch.object(TapMySQL, "guess_key_type") as parse_key,
        patch("tap_mysql.tap.SSHTunnelForwarder") as forwarder,
        patch("tap_mysql.tap.atexit.register"),
        patch("tap_mysql.tap.signal.signal"),
    ):
        forwarder.return_value.local_bind_host = "127.0.0.1"
        forwarder.return_value.local_bind_port = 12345
        TapMySQL(config=config)

    forwarder.assert_called_once_with(
        ssh_address_or_host=("bastion", 2222),
        ssh_username="operator",
        ssh_pkey=parse_key.return_value,
        ssh_private_key_password=None,
        remote_bind_address=("database", expected_port),
    )
