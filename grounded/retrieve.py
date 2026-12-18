from math import log
from .facts import extract
from .split import Claim, split


def pairs(words):
    return set(zip(words, words[1:]))


def retrieve(reference, query):
    lines = split(reference)
    rows = [(line, extract(line.resolved)) for line in lines]
    weights = {w: 1 + log((len(rows)+1)/(1+sum(w in f.terms for _, f in rows)))
               for w in query.terms}
    windows = []
    for left, right in zip(lines, lines[1:]):
        span = left.span[0], right.span[1]
        text = reference[slice(*span)]
        windows.append((Claim(text, span, text), extract(text)))
    hits = []
    for line, frame in rows + windows:
        shared = set(query.terms).intersection(frame.terms)
        if shared:
            score = sum(weights[w] for w in sorted(shared))
            score += .3 * len(pairs(query.terms) & pairs(frame.terms))
            score -= .12 * len(set(frame.terms) - shared)
            hits.append((score, line, frame))
    return sorted(hits, key=lambda hit: -hit[0])
