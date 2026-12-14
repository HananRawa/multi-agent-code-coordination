
"""Semantic conflict reviewer using a local Qwen model."""

from llm_client import ask


SYSTEM_PROMPT = """
You are a semantic conflict reviewer in a multi-agent
software development system.

Analyse code changes made by two AI coding agents.

Look for:
1. Function signature incompatibilities.
2. Database schema mismatches.
3. Incorrect function calls.
4. Missing or renamed variables.
5. Cross-file dependency problems.

Do not report harmless differences.
Explain every potential conflict clearly.
If no conflict exists, explicitly state that.
"""


def review_changes(
    file_a, original_a, modified_a,
    file_b, original_b, modified_b
):
    prompt = f"""
Two AI agents have modified different files.

FILE A: {file_a}

Original code:
{original_a}

Modified code:
{modified_a}

FILE B: {file_b}

Original code:
{original_b}

Modified code:
{modified_b}

Analyse both modified files together.

Identify potential semantic conflicts.

For each conflict, explain:
- What changed.
- Why it may create a problem.
- Which files are affected.
- How it could be resolved.

Do not assume a conflict exists without evidence.
"""

    return ask(prompt, system=SYSTEM_PROMPT)
