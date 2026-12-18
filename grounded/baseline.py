"""Maximum fraction of distinct answer words found in one policy sentence."""
import re


def baseline(reference, claim):
    def tokens(s):
        return set(re.findall(r"\w+", s.lower()))

    words = tokens(claim)
    score = max(len(words & tokens(s)) for s in re.split(r"[.!?\n]", reference)) / max(1, len(words))
    if score >= .8:
        return "SUPPORTED"
    if score >= .5:
        return "PARTIAL"
    return "UNSUPPORTED" if score else "OFF_TOPIC"
