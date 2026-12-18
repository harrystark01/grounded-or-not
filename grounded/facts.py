import re
from dataclasses import dataclass
from decimal import Decimal

NUM = dict(zip("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty ninety".split(), [*range(21), 30, 40, 50, 60, 90]))
UNITS = re.compile(r"(?:(within|at least|up to)\s+)?(\$)?(\d+(?:\.\d+)?)(?:\s*[-–]\s*(\d+))?(?:\s*(business days?|days?|weeks?|months?|years?|hours?|kg|dollars?|%|percent)\b|(%))?")
ALIASES = {"reimbursement":"refund", "permitted":"allowed", "mandatory":"required",
           "delivery":"shipment", "complimentary":"free", "purchase":"order",
           "excluded":"included", "unavailable":"available", "forbidden":"allowed",
           "optional":"required", "nonrefundable":"refundable"}
STOP = set("a an the be is are was were it they to of on for in and but do does not no never can may must will always only also sometimes might perhaps probably possibly seems at least up within if unless".split())
MODES = set("must may can always sometimes only also never".split())


@dataclass(frozen=True)
class Frame:
    terms: tuple
    quantities: tuple
    negative: tuple
    modes: tuple
    condition: str
    hedge: bool


def stem(w):
    if w.endswith("ies"):
        w = w[:-3] + "y"
    elif len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us")):
        w = w[:-1]
    return ALIASES.get(w, w)


def extract(text):
    s = re.sub(r"\b\w+\b", lambda m: str(NUM.get(m[0], m[0])), text.lower().replace("n't", " not"))
    cond = re.search(r"\b(if|unless|only for)\b.*", s)
    quantities = []
    for m in UNITS.finditer(s):
        bound, money, lo, hi, unit, pct = m.groups()
        unit = "dollar" if money else (unit or pct or "count").rstrip("s").replace("percent", "%")
        values = [Decimal(x) * (7 if unit == "week" else 1) for x in (lo, hi) if x]
        before = [stem(w) for w in re.findall("[a-z]+", s[:m.start()]) if w not in STOP]
        quantities.append((before[-1] if before else "", bound or "",
                           "-".join(format(v, "f") for v in values), "day" if unit == "week" else unit))
    words = re.findall("[a-z]+", UNITS.sub(" ", s))
    terms, negative = [], []
    negate = False
    for w in words:
        if w in ("no", "not", "never"):
            negate = True
        if w in STOP:
            continue
        term = stem(w)
        terms.append(term)
        if negate != (w in {"excluded", "unavailable", "forbidden", "optional", "nonrefundable"}):
            negative.append(term)
        negate = False
    return Frame(tuple(terms), tuple(quantities), tuple(negative), tuple(sorted(MODES.intersection(words))),
                 cond[0] if cond else "", bool(set(words) & set("might perhaps probably possibly seems".split())))
