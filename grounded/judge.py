from dataclasses import asdict
from .facts import extract
from .retrieve import retrieve

VERDICTS = "SUPPORTED CONTRADICTED PARTIAL UNSUPPORTED OFF_TOPIC UNCERTAIN".split()
MODAL_CONFLICTS = [("may", "must"), ("can", "must"), ("only", "also"), ("always", "sometimes")]


def compare(a, p):
    shared = set(a.terms) & set(p.terms)
    extra = sorted(set(a.terms) - shared)
    missing = sorted(set(p.terms) - shared)
    if a.hedge or p.hedge:
        return "UNCERTAIN", "Hedged wording", .4
    if len(shared) < 2 and (extra or missing):
        return "UNSUPPORTED", "Topic match only: " + ", ".join(sorted(shared)), .7
    if a.condition and p.condition and a.condition != p.condition:
        return "UNCERTAIN", "Conditions differ", .4
    for anchor, bound, value, unit in a.quantities:
        for key, limit, number, scale in p.quantities:
            if anchor == key and (value, unit) != (number, scale):
                return "CONTRADICTED", f"Policy: {number} {scale}, answer: {value} {unit}", .95
            if anchor == key and bound != limit and bound and limit:
                return "UNCERTAIN", "Different bounds", .4
    flips = shared & (set(a.negative) ^ set(p.negative))
    if flips:
        return "CONTRADICTED", "Opposite polarity: " + ", ".join(sorted(flips)), .92
    for x, y in MODAL_CONFLICTS:
        if (x in a.modes and y in p.modes) or (y in a.modes and x in p.modes):
            return "CONTRADICTED", f"Conflicting modes: {x} / {y}", .85
    if p.condition and not a.condition:
        return "PARTIAL", "Missing condition: " + p.condition, .85
    if len(shared) / len(set(a.terms)) < .5:
        return "UNCERTAIN", "Low coverage with multiple matches", .35
    if extra:
        return "PARTIAL", "Unverified words: " + ", ".join(extra), .65
    if a.quantities != p.quantities or set(a.modes) != set(p.modes) or missing:
        return "PARTIAL", "Different scope: " + ", ".join(missing or ["quantity or modality"]), .65
    return "SUPPORTED", "Matching terms, polarity, quantities and scope", .9


def judge(reference, claim):
    frame = extract(claim.resolved)
    hits = retrieve(reference, frame)
    evidence = policy = None
    if hits:
        score, evidence, policy = hits[0]
        verdict, reason, confidence = compare(frame, policy)
        for other, _, alt in hits[1:]:
            if score - other > .05:
                break
            if {verdict, compare(frame, alt)[0]} == {"SUPPORTED", "CONTRADICTED"}:
                verdict, reason, confidence = "UNCERTAIN", "Conflicting evidence", .3
                break
    else:
        verdict, reason, confidence = "OFF_TOPIC", "No shared content terms", .65
    return dict(claim=claim.text, span=claim.span, verdict=verdict, confidence=confidence,
                evidence=evidence.text if evidence else None, evidence_span=evidence.span if evidence else None,
                reason=reason, facts=dict(answer=asdict(frame), policy=asdict(policy) if policy else None))
