import pytest
from grounded.evaluate import score, mutations, transformed, ratio


def test_accounting():
    m, errors = score("dev")
    assert sum(m.values()) == 42
    assert sum(n for (a,b), n in m.items() if a != b) == len(errors)
    assert ratio(1, 2) == "1/2 (50.0%)"


@pytest.mark.parametrize("ref,kind,text,gold", [x for x in mutations("dev") if x[1] != "out-of-map"])
def test_transforms(ref, kind, text, gold):
    assert transformed(ref, text) == gold
