from ast_analyser.analyser import diff_units, extract_units

BASE = '''
TAX_RATE = 0.10

def add(a, b):
    return a + b

class Cart:
    def total(self, items):
        return sum(items)
'''


def test_extracts_functions_methods_and_constants():
    units = extract_units(BASE)
    assert set(units) == {"TAX_RATE", "add", "Cart.total"}
    assert units["add"]["kind"] == "function"
    assert units["Cart.total"]["kind"] == "method"
    assert units["TAX_RATE"]["kind"] == "constant"


def test_signature_is_recorded():
    assert extract_units(BASE)["add"]["signature"] == "a, b"


def test_comment_and_formatting_changes_are_ignored():
    edited = BASE.replace("return a + b", "# add them\n    return a+b")
    assert diff_units(BASE, edited) == {}


def test_modified_added_and_removed_are_detected():
    edited = BASE.replace("0.10", "0.18")
    edited = edited.replace("return a + b", "return a + b + 1")
    edited += "\ndef sub(a, b):\n    return a - b\n"
    assert diff_units(BASE, edited) == {
        "TAX_RATE": "modified",
        "add": "modified",
        "sub": "added",
    }
    removed = BASE.split("class Cart")[0]
    assert diff_units(BASE, removed) == {"Cart.total": "removed"}
