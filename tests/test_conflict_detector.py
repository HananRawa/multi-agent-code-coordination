from pathlib import Path

from conflict_detector.detector import detect_conflicts

BASE = '''
def login(user, password):
    return True

def logout(user):
    return None
'''


def test_both_modify_same_function_differently_is_conflict():
    a = BASE.replace("return True", "return user == 'a'")
    b = BASE.replace("return True", "return password != ''")
    assert detect_conflicts(BASE, a, b) == [
        {"unit": "login", "kind": "both_modified"}
    ]


def test_different_functions_is_not_conflict():
    a = BASE.replace("return True", "return False")
    b = BASE.replace("return None", "return 0")
    assert detect_conflicts(BASE, a, b) == []


def test_identical_change_is_not_conflict():
    a = BASE.replace("return True", "return False")
    assert detect_conflicts(BASE, a, a) == []


def test_removed_vs_modified_is_conflict():
    a = BASE.split("def logout")[0]
    b = BASE.replace("return None", "return 0")
    assert detect_conflicts(BASE, a, b) == [
        {"unit": "logout", "kind": "removed_vs_modified"}
    ]


def test_both_removed_is_not_conflict():
    a = BASE.split("def logout")[0]
    assert detect_conflicts(BASE, a, a) == []


def test_both_add_same_name_with_different_code_is_conflict():
    a = BASE + "\ndef helper():\n    return 1\n"
    b = BASE + "\ndef helper():\n    return 2\n"
    assert detect_conflicts(BASE, a, b) == [
        {"unit": "helper", "kind": "both_added"}
    ]


def test_both_add_different_names_is_not_conflict():
    a = BASE + "\ndef helper_a():\n    return 1\n"
    b = BASE + "\ndef helper_b():\n    return 2\n"
    assert detect_conflicts(BASE, a, b) == []


def test_on_real_payment_module():
    base = (Path(__file__).parent.parent / "toy_app" / "payment.py").read_text()
    # Agent A changes the tax rate, agent B changes charge()
    a = base.replace("TAX_RATE = 0.10", "TAX_RATE = 0.18")
    b = base.replace("return True", "return 'charged'")
    assert detect_conflicts(base, a, b) == []
    # Both agents change charge() differently
    c = base.replace("return True", "return 1")
    assert detect_conflicts(base, b, c) == [
        {"unit": "charge", "kind": "both_modified"}
    ]
