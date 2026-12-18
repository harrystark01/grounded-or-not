import json
from pathlib import Path
from collections import Counter
from grounded.baseline import baseline


def test_split():
    dev, test = [json.loads(Path(f"cases/{part}.json").read_text()) for part in ("dev", "heldout")]
    assert not {r["answer"] for r in dev} & {r["answer"] for r in test}
    counts = Counter(v for r in test for v in r["gold"])
    print(len(dev), len(test), counts)
    assert len(counts) == 6 and min(counts.values()) >= 5 and counts["CONTRADICTED"] >= 10


def test_baseline():
    assert baseline("Delivery takes three days.", "Delivery takes four days.") == "PARTIAL"
