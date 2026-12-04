"""AST analyser: turns Python source code into a map of its parts.

Each "unit" is a top-level function, a method (named Class.method), or a
module-level constant (like TAX_RATE). For every unit we store a fingerprint
of its code. Comments and formatting are NOT part of the fingerprint, so
changing only comments or spacing is not treated as a change.
"""
import ast


def _fingerprint(node):
    """A string that changes only when the code's structure changes."""
    return ast.dump(node)


def extract_units(source):
    """Return {unit_name: {"kind": ..., "fingerprint": ..., "signature": ...}}."""
    tree = ast.parse(source)
    units = {}

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            units[node.name] = {
                "kind": "function",
                "fingerprint": _fingerprint(node),
                "signature": ast.unparse(node.args),
            }
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    units[f"{node.name}.{item.name}"] = {
                        "kind": "method",
                        "fingerprint": _fingerprint(item),
                        "signature": ast.unparse(item.args),
                    }
        elif isinstance(node, ast.Assign):
            # Module-level constants such as TAX_RATE = 0.10
            for target in node.targets:
                if isinstance(target, ast.Name):
                    units[target.id] = {
                        "kind": "constant",
                        "fingerprint": _fingerprint(node.value),
                        "signature": None,
                    }
    return units


def diff_units(base_source, new_source):
    """Compare two versions of a file.

    Returns {unit_name: "added" | "removed" | "modified"}. Unchanged units
    are left out.
    """
    base = extract_units(base_source)
    new = extract_units(new_source)
    changes = {}

    for name in new.keys() - base.keys():
        changes[name] = "added"
    for name in base.keys() - new.keys():
        changes[name] = "removed"
    for name in base.keys() & new.keys():
        if base[name]["fingerprint"] != new[name]["fingerprint"]:
            changes[name] = "modified"
    return changes
