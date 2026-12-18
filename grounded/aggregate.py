from .split import split
from .facts import extract
from .judge import judge, VERDICTS


def check(reference, answer):
    rows = [judge(reference, c) for c in split(answer)]
    counts = {v: sum(r["verdict"] == v for r in rows) for v in VERDICTS}
    omissions = []
    for line in split(reference):
        f = extract(line.resolved)
        priority = 2 if f.quantities or f.negative else int(bool(f.condition or "must" in f.modes or "required" in f.terms))
        touched = any(r["evidence_span"] and r["evidence_span"][0] <= line.span[0]
                      and line.span[1] <= r["evidence_span"][1] for r in rows)
        if priority and not touched:
            omissions.append(dict(text=line.text, span=line.span, priority=priority))
    return dict(claims=rows, counts=counts, unsafe=bool(counts["CONTRADICTED"]),
                score=round((counts["SUPPORTED"] + .5 * counts["PARTIAL"]) / len(rows), 4) if rows else None,
                omissions=sorted(omissions, key=lambda x: -x["priority"]))
