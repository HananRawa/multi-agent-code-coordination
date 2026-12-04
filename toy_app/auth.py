"""Auth module: registering users and logging in.

Toy version only. Real apps must use a salted password hash such as bcrypt.
"""
import hashlib
import sqlite3


def hash_password(password):
    """Return a SHA-256 hex digest of the password."""
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(conn, username, password):
    """Create a user and return the new user's id."""
    if not username or not password:
        raise ValueError("username and password are required")
    try:
        cursor = conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, hash_password(password)),
        )
    except sqlite3.IntegrityError:
        raise ValueError("username already taken")
    conn.commit()
    return cursor.lastrowid


def login(conn, username, password):
    """Return the user's id if the credentials are correct, otherwise None."""
    row = conn.execute(
        "SELECT id, password_hash FROM users WHERE username = ?", (username,)
    ).fetchone()
    if row is None:
        return None
    user_id, stored_hash = row
    if stored_hash == hash_password(password):
        return user_id
    return None
