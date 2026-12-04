"""Payment module: totals, creating orders and charging them."""

TAX_RATE = 0.10


def calculate_total(prices, tax_rate=TAX_RATE):
    """Return the sum of prices plus tax, rounded to 2 decimals."""
    subtotal = sum(prices)
    return round(subtotal * (1 + tax_rate), 2)


def create_order(conn, user_id, amount):
    """Create a pending order for an existing user and return the order id."""
    if amount <= 0:
        raise ValueError("amount must be positive")
    user = conn.execute("SELECT id FROM users WHERE id = ?", (user_id,)).fetchone()
    if user is None:
        raise ValueError("user does not exist")
    cursor = conn.execute(
        "INSERT INTO orders (user_id, amount) VALUES (?, ?)", (user_id, amount)
    )
    conn.commit()
    return cursor.lastrowid


def charge(conn, order_id):
    """Mark an order as paid. Return True if charged, False if already paid."""
    row = conn.execute(
        "SELECT status FROM orders WHERE id = ?", (order_id,)
    ).fetchone()
    if row is None:
        raise ValueError("order not found")
    if row[0] == "paid":
        return False
    conn.execute("UPDATE orders SET status = 'paid' WHERE id = ?", (order_id,))
    conn.commit()
    return True
