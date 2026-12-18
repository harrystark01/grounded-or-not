"""Positional scoring. Extra and missing predictions remain visible."""
from collections import Counter
from itertools import zip_longest
import json
from pathlib import Path
import re
from .baseline import baseline
from .judge import judge, VERDICTS
from .split import split

ROOT = Path(__file__).resolve().parents[1] / "cases"
KEYS = VERDICTS + ["NONE"]


def cases(part):
    for row in json.loads((ROOT / f"{part}.json").read_text(encoding="utf8")):
        yield (ROOT / "policies" / (row["policy"] + ".txt")).read_text(encoding="utf8"), row


def ratio(n, d):
    return f"{n}/{d} ({100*n/d:.1f}%)" if d else "0/0 (n/a)"


def score(part, naive=False):
    matrix = Counter()
    errors = []
    for ref, row in cases(part):
        pred = [baseline(ref, c.resolved) if naive else judge(ref, c)["verdict"] for c in split(row["answer"])]
        for gold, got in zip_longest(row["gold"], pred, fillvalue="NONE"):
            matrix[gold, got] += 1
            if gold != got:
                errors.append(f"{row['answer']} | {gold} -> {got}")
    return matrix, errors


def table(part, naive=False):
    m, errors = score(part, naive)
    out = [part + (" baseline" if naive else " rules"), "gold/pred     S  C  P  U  O  A  -   precision        recall"]
    f1 = []
    for v in KEYS:
        row = [m[v, w] for w in KEYS]
        predicted = sum(m[w, v] for w in KEYS)
        if v != "NONE":
            f1.append(2*m[v, v]/max(1, predicted+sum(row)))
        out.append(f"{v:12}" + "".join(f"{n:3}" for n in row) +
                   f"   {ratio(m[v,v], predicted):17}{ratio(m[v,v],sum(row))}")
    n = sum(m.values())
    out.append("accuracy " + ratio(n-len(errors), n) + f"  macro F1 {sum(f1)/6:.3f}")
    out.append("abstain " + ratio(sum(m[w,"UNCERTAIN"] for w in KEYS), sum(c for (_,v),c in m.items() if v!="NONE")) +
               "  false support " + ratio(sum(m[w,"SUPPORTED"] for w in VERDICTS[1:]),
                                         sum(c for (g,v),c in m.items() if g in VERDICTS[1:])))
    if not naive:
        out.extend(errors)
    return "\n".join(out)


# Independent fixtures, never imported from the engine dictionary.
SWAPS = {"in-map": {"refunds":"reimbursements", "delivery":"shipment", "required":"mandatory",
                    "allowed":"permitted", "free":"complimentary"},
         "out-of-map": {"trials":"demos", "tracking":"tracing", "coverage":"protection",
                        "owners":"proprietors", "students":"pupils", "processing":"handling",
                        "parcels":"packages", "free":"gratis", "members":"subscribers"}}


def mutations(part):
    for ref, row in cases(part):
        for claim, gold in zip(split(row["answer"]), row["gold"]):
            if gold != "SUPPORTED":
                continue
            s = claim.resolved
            other = "Zebras graze quietly"
            yield ref, "append", s + ". " + other, [gold, "OFF_TOPIC"]
            yield ref, "reorder", other + ". " + s, ["OFF_TOPIC", gold]
            for name, swaps in SWAPS.items():
                changed = re.sub(r"\b("+"|".join(swaps)+r")\b", lambda m: swaps[m[0].lower()], s, count=1, flags=re.I)
                if changed != s:
                    yield ref, name, changed, [gold]
            changed = re.sub(r"\b(?:\d+|two|three|thirty)\b", "4", s, count=1)
            if changed != s:
                yield ref, "number", changed, ["CONTRADICTED"]
            if " not " in s:
                changed = s.replace(" not ", " ", 1)
            else:
                changed = re.sub(r"\b(is|are|must|may|can)\b", r"\1 not", s, count=1)
                if changed == s:
                    changed = re.sub(r"\b(take|last|cost|receive)(s?)\b",
                                     lambda m: ("does" if m[2] else "do")+" not "+m[1], s, count=1)
            if changed != s:
                yield ref, "negation", changed, ["CONTRADICTED"]


def transformed(ref, s):
    return [judge(ref, c)["verdict"] for c in split(s)]


def meta(part):
    totals, passed, failures = Counter(), Counter(), []
    for ref, kind, s, expected in mutations(part):
        totals[kind] += 1
        if transformed(ref, s) == expected:
            passed[kind] += 1
        else:
            failures.append(kind+" miss: "+s)
    n = sum(r["gold"].count("SUPPORTED") for _,r in cases(part))
    return "\n".join([f"{k} {ratio(passed[k],v)} skipped {n-v}" for k,v in totals.items()] + failures)


def report():
    return "\n\n".join([x for part in ("dev", "heldout") for x in (table(part, True), table(part), meta(part))]
                       + [table("adversarial")])
