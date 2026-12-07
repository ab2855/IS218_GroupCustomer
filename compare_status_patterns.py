"""Compare the State pattern with the queue's production transition table.

Run ``python compare_status_patterns.py``. Both implementations are checked
against the requirements for every current/requested status pair. The State
classes below are an experiment, not an alternate production workflow.
"""

import ast
import inspect
import json
from pathlib import Path

from repair_queue import ALLOWED_CHANGES


class State:
    """A final state rejects every transition unless a subclass overrides it."""

    def advance(self, requested):
        raise ValueError(f"Cannot change {self.label} to {requested}.")


class Pending(State):
    label = "Pending review"

    def advance(self, requested):
        if requested == "Accepted":
            return Accepted()
        if requested == "Declined":
            return Declined()
        return super().advance(requested)


class Accepted(State):
    label = "Accepted"

    def advance(self, requested):
        if requested == "Completed":
            return Completed()
        return super().advance(requested)


class Declined(State):
    label = "Declined"


class Completed(State):
    label = "Completed"


STATES = {
    "Pending review": Pending,
    "Accepted": Accepted,
    "Declined": Declined,
    "Completed": Completed,
}


def state_allows(current, requested):
    try:
        return STATES[current]().advance(requested).label == requested
    except ValueError:
        return False


def table_allows(current, requested):
    return requested in ALLOWED_CHANGES[current]


def source_lines(source):
    """Count nonblank, noncomment lines; include class docstrings consistently."""
    return sum(
        bool(line.strip()) and not line.lstrip().startswith("#")
        for line in source.splitlines()
    )


def declaration_source(path, name):
    source = Path(path).read_text(encoding="utf-8")
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == name
            for target in node.targets
        ):
            return ast.get_source_segment(source, node)
    raise LookupError(name)


def main():
    expected = {
        ("Pending review", "Accepted"),
        ("Pending review", "Declined"),
        ("Accepted", "Completed"),
    }
    pairs = []
    for current in STATES:
        for requested in STATES:
            state_result = state_allows(current, requested)
            table_result = table_allows(current, requested)
            if state_result != table_result or state_result != (
                (current, requested) in expected
            ):
                raise AssertionError(f"Pattern mismatch: {current} -> {requested}")
            pairs.append(
                {"current": current, "requested": requested, "allowed": state_result}
            )

    this_file = Path(__file__)
    state_source = "\n".join(
        inspect.getsource(item)
        for item in (State, Pending, Accepted, Declined, Completed, state_allows)
    ) + declaration_source(this_file, "STATES")
    table_source = (
        declaration_source(this_file.with_name("repair_queue.py"), "ALLOWED_CHANGES")
        + "\n"
        + inspect.getsource(table_allows)
    )
    result = {
        "pairs_checked": len(pairs),
        "allowed": sum(pair["allowed"] for pair in pairs),
        "rejected": sum(not pair["allowed"] for pair in pairs),
        "state_nonblank_noncomment_lines": source_lines(state_source),
        "table_nonblank_noncomment_lines": source_lines(table_source),
        "count_scope": "Transition declarations, dispatch, and boolean adapter; "
        "excludes storage and shared comparison harness; "
        "includes the State base-class docstring.",
        "decision": "Keep the transition table: four states and three simple "
        "edges are visible together. State classes become useful "
        "if states gain distinct behavior beyond allowed changes.",
        "pairs": pairs,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
