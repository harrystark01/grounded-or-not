import pytest
from grounded.evaluate import cases, transformed, mutations


@pytest.mark.parametrize("idx,pair", list(enumerate(cases("adversarial"), 1)))
def test_probes(idx, pair, request):
    ref, row = pair
    if idx in (1, 3, 6, 8, 9, 10):
        request.node.add_marker(pytest.mark.xfail(strict=True, reason=f"known_failures.md #{idx}"))
    assert transformed(ref, row["answer"]) == row["gold"]


@pytest.mark.xfail(strict=True, reason="may interpreted as conflict")
def test_hedge():
    ref, row = list(cases("heldout"))[8]
    assert transformed(ref, row["answer"]) == row["gold"]


@pytest.mark.parametrize("ref,kind,s,gold", [m for p in ("dev","heldout") for m in mutations(p) if m[1]=="out-of-map"])
@pytest.mark.xfail(strict=True, reason="outside vocabulary")
def test_unknown(ref, kind, s, gold):
    assert transformed(ref, s) == gold

