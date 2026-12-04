import pytest

from toy_app import auth, payment


def test_calculate_total_adds_tax():
    assert payment.calculate_total([100, 50]) == 165.0


def test_create_order_and_charge(conn):
    user_id = auth.register_user(conn, "hanan", "secret123")
    order_id = payment.create_order(conn, user_id, 250.0)
    assert payment.charge(conn, order_id) is True
    status = conn.execute(
        "SELECT status FROM orders WHERE id = ?", (order_id,)
    ).fetchone()[0]
    assert status == "paid"


def test_charging_twice_returns_false(conn):
    user_id = auth.register_user(conn, "hanan", "secret123")
    order_id = payment.create_order(conn, user_id, 250.0)
    payment.charge(conn, order_id)
    assert payment.charge(conn, order_id) is False


def test_order_for_missing_user_rejected(conn):
    with pytest.raises(ValueError):
        payment.create_order(conn, 999, 100.0)


def test_non_positive_amount_rejected(conn):
    user_id = auth.register_user(conn, "hanan", "secret123")
    with pytest.raises(ValueError):
        payment.create_order(conn, user_id, 0)
