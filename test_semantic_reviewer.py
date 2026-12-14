
from resolver.semantic_reviewer import review_changes

# Agent A: Database schema changes
original_schema = """
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    status TEXT NOT NULL
);
"""

modified_schema = """
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    order_status TEXT NOT NULL
);
"""

# Agent B: Payment module changes
original_payment = """
def refund(conn, order_id):
    pass
"""

modified_payment = """
def refund(conn, order_id):
    row = conn.execute(
        "SELECT status FROM orders WHERE id = ?",
        (order_id,)
    ).fetchone()

    return row[0]
"""

# Ask Qwen to review both agents' changes
result = review_changes(
    "db_schema.py",
    original_schema,
    modified_schema,
    "payment.py",
    original_payment,
    modified_payment
)

print("\n========== SEMANTIC REVIEW REPORT ==========\n")
print(result)
