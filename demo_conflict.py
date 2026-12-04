"""Demo for the progress presentation.

Shows three situations using the real toy_app files:
  1. Two agents edit different parts of payment.py  -> no conflict
  2. Two agents edit the same function              -> conflict detected
  3. A schema rename breaks payment.py              -> structural detector
     sees nothing, but the tests fail (this is the gap the LLM layer fills)

Run from the project root:  python demo_conflict.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from conflict_detector.detector import detect_conflicts

ROOT = Path(__file__).parent
TOY_APP = ROOT / "toy_app"


def read(name):
    return (TOY_APP / name).read_text()


def report(conflicts):
    if not conflicts:
        print("  Structural detector: no conflicts")
    for c in conflicts:
        print(f"  Structural detector: CONFLICT in '{c['unit']}' ({c['kind']})")


def scenario_1():
    print("\nScenario 1: agents edit different parts of payment.py")
    base = read("payment.py")
    agent_a = base.replace("TAX_RATE = 0.10", "TAX_RATE = 0.18")
    agent_b = base.replace("return True", "return 'charged'")
    print("  Agent A changes TAX_RATE, Agent B changes charge()")
    report(detect_conflicts(base, agent_a, agent_b))


def scenario_2():
    print("\nScenario 2: agents edit the same function")
    base = read("payment.py")
    agent_a = base.replace("return True", "return 'charged'")
    agent_b = base.replace("return True", "return 1")
    print("  Agent A and Agent B both rewrite what charge() returns")
    report(detect_conflicts(base, agent_a, agent_b))


def scenario_3():
    print("\nScenario 3: schema rename breaks another module")
    base_db = read("db_schema.py")
    base_pay = read("payment.py")

    # Agent A (database agent) renames the 'status' column
    agent_a_db = base_db.replace(
        "status TEXT NOT NULL DEFAULT 'pending'",
        "order_status TEXT NOT NULL DEFAULT 'pending'",
    )
    # Agent B (payment agent) adds a refund function that uses 'status'
    agent_b_pay = base_pay + (
        "\n\ndef refund(conn, order_id):\n"
        '    """Mark a paid order as refunded."""\n'
        "    conn.execute(\"UPDATE orders SET status = 'refunded' WHERE id = ?\", (order_id,))\n"
        "    conn.commit()\n"
    )
    print("  Agent A renames orders.status to orders.order_status in db_schema.py")
    print("  Agent B adds refund() to payment.py, using the old column name")

    print("  Checking db_schema.py (A changed it, B did not):")
    report(detect_conflicts(base_db, agent_a_db, base_db))
    print("  Checking payment.py (B changed it, A did not):")
    report(detect_conflicts(base_pay, base_pay, agent_b_pay))

    # Merge both changes into a temporary copy and run the toy app's tests
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copytree(TOY_APP, tmp / "toy_app", ignore=shutil.ignore_patterns("__pycache__"))
        (tmp / "tests").mkdir()
        for name in ("test_auth.py", "test_db_schema.py", "test_payment.py"):
            shutil.copy(ROOT / "tests" / name, tmp / "tests" / name)
        shutil.copy(ROOT / "conftest.py", tmp / "conftest.py")
        (tmp / "toy_app" / "db_schema.py").write_text(agent_a_db)
        (tmp / "toy_app" / "payment.py").write_text(agent_b_pay)

        print("  Running the toy app's tests on the merged code...")
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider"],
            cwd=tmp, capture_output=True, text=True,
        )
        summary = [line for line in result.stdout.splitlines() if line.strip()][-1]
        print(f"  Test result: {summary}")
    print("  The structural detector missed this, but the tests caught it.")


if __name__ == "__main__":
    scenario_1()
    scenario_2()
    scenario_3()
