from toy_app import db_schema


def test_create_tables_makes_users_and_orders(conn):
    assert db_schema.table_names(conn) == ["orders", "users"]


def test_create_tables_is_safe_to_run_twice(conn):
    db_schema.create_tables(conn)
    assert db_schema.table_names(conn) == ["orders", "users"]
