"""Offline tests for SSH tunnel key selection."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from sqlalchemy.engine import make_url

from tap_mysql.tap import TapMySQL


@pytest.mark.parametrize("key_data", [None, "", "configured-key"])
def test_tunnel_uses_optional_private_key(key_data: str | None) -> None:
    """Pass through the parsed key or let the forwarder discover keys."""
    config = {"host": "bastion", "port": 22, "username": "operator"}
    if key_data is not None:
        config["private_key"] = key_data
    url = make_url("mysql+pymysql://user:password@database:3306/schema")
    with patch("tap_mysql.tap.MySQLConnector"):
        tap = TapMySQL(config={"sqlalchemy_url": str(url)})

    with (
        patch.object(tap, "guess_key_type") as parse_key,
        patch("tap_mysql.tap.SSHTunnelForwarder") as forwarder,
        patch("tap_mysql.tap.atexit.register"),
        patch("tap_mysql.tap.signal.signal"),
    ):
        forwarder.return_value.local_bind_host = "127.0.0.1"
        forwarder.return_value.local_bind_port = 12345
        tap.ssh_tunnel_connect(ssh_config=config, url=url)

    if key_data:
        parse_key.assert_called_once_with(key_data)
    else:
        parse_key.assert_not_called()
    forwarder.assert_called_once_with(
        ssh_address_or_host=("bastion", 22),
        ssh_username="operator",
        ssh_pkey=parse_key.return_value if key_data else None,
        ssh_private_key_password=None,
        remote_bind_address=("database", 3306),
    )
