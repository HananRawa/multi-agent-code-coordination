"""Structural conflict detector.

Given the base version of a file and the versions produced by two agents,
report the places where the two agents' changes collide.
"""
from ast_analyser.analyser import diff_units, extract_units


def detect_conflicts(base_source, source_a, source_b):
    """Return a list of conflicts between agent A's and agent B's versions.

    Each conflict is a dict: {"unit": name, "kind": description}.
    Two agents making the exact same change is not a conflict.
    """
    changes_a = diff_units(base_source, source_a)
    changes_b = diff_units(base_source, source_b)
    units_a = extract_units(source_a)
    units_b = extract_units(source_b)

    conflicts = []
    for name in sorted(changes_a.keys() & changes_b.keys()):
        type_a, type_b = changes_a[name], changes_b[name]

        if type_a == "removed" and type_b == "removed":
            continue  # both deleted it, they agree
        if type_a == "removed" or type_b == "removed":
            conflicts.append({"unit": name, "kind": "removed_vs_modified"})
            continue

        same_result = units_a[name]["fingerprint"] == units_b[name]["fingerprint"]
        if same_result:
            continue  # identical change, they agree
        kind = "both_added" if type_a == "added" else "both_modified"
        conflicts.append({"unit": name, "kind": kind})
    return conflicts
