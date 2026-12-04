import pytest

from toy_app import auth


def test_register_and_login_success(conn):
    user_id = auth.register_user(conn, "hanan", "secret123")
    assert auth.login(conn, "hanan", "secret123") == user_id


def test_login_wrong_password_fails(conn):
    auth.register_user(conn, "hanan", "secret123")
    assert auth.login(conn, "hanan", "wrong") is None


def test_login_unknown_user_fails(conn):
    assert auth.login(conn, "nobody", "x") is None


def test_duplicate_username_rejected(conn):
    auth.register_user(conn, "hanan", "secret123")
    with pytest.raises(ValueError):
        auth.register_user(conn, "hanan", "other")


def test_empty_password_rejected(conn):
    with pytest.raises(ValueError):
        auth.register_user(conn, "hanan", "")
