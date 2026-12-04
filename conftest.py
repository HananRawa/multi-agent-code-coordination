"""Shared test setup. Its location in the project root also lets pytest find toy_app."""
import pytest

from toy_app import db_schema


@pytest.fixture
def conn():
    connection = db_schema.get_connection()
    db_schema.create_tables(connection)
    yield connection
    connection.close()
