from pathlib import Path

import pytest
from grounded.evaluate import cases, transformed, mutations


def probes():
    for i, (ref, row) in enumerate(cases("adversarial"), 1):
        yield f"A{i:02}", ref, row["answer"], row["gold"], i in {1, 3, 6, 8, 9, 10}
    ref, row = list(cases("heldout"))[8]
    yield "H09", ref, row["answer"], row["gold"], True
    for split, prefix, suffix in [("dev", "D", ""), ("heldout", "H", "-S")]:
        swaps = (m for m in mutations(split) if m[1] == "out-of-map")
        for i, (ref, _, text, gold) in enumerate(swaps, 1):
            yield f"{prefix}{i:02}{suffix}", ref, text, gold, True


def parameters():
    for key, ref, text, gold, expected_failure in probes():
        marks = []
        if expected_failure:
            marks.append(pytest.mark.xfail(strict=True, raises=AssertionError,
                                           reason=f"known_failures.md {key}"))
        yield pytest.param(ref, text, gold, id=key, marks=marks)


PARAMS = list(parameters())


@pytest.mark.parametrize("ref,text,gold", PARAMS)
def test_probe(ref, text, gold):
    assert transformed(ref, text) == gold


def test_one_entry_per_xfail():
    path = Path(__file__).resolve().parents[1] / "known_failures.md"
    rows = [line for line in path.read_text(encoding="utf8").splitlines() if line.startswith("|")][2:]
    documented = {}
    for row in rows:
        key, text, gold, predicted, reason = [s.strip() for s in row.strip("|").split("|")]
        assert key not in documented and reason
        documented[key] = (text, [gold], [predicted])

    marked = {}
    for param in PARAMS:
        if any(mark.name == "xfail" for mark in param.marks):
            ref, text, gold = param.values
            assert param.id not in marked
            marked[param.id] = (text, gold, transformed(ref, text))
    assert len(marked) == len({row[0] for row in marked.values()}) == 17
    assert documented == marked
