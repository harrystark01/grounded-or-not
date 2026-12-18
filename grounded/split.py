import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Claim:
    text: str
    span: tuple[int, int]
    resolved: str


VERB = re.compile(r"\b(?:is|are|was|can|must|may|will|might|should|has|have|takes?|costs?|lasts?|receive|requires?|includes?|offers?|covers?|supports?)\b", re.I)


def split(text):
    result, subject = [], ""
    start = 0
    for end in re.finditer(r"(?<!\d)\.|\.(?!\d)|[!?\n•]|$", text):
        line = text[start:end.start()]
        base, start = start, end.end()
        if end.group() == "?":
            continue
        cuts = [0]
        for m in re.finditer(r";|\b(?:and|but)\b", line, re.I):
            if VERB.search(line[cuts[-1]:m.start()]) and VERB.search(line[m.end():]):
                cuts.extend(m.span())
        cuts.append(len(line))
        for a, b in zip(cuts[::2], cuts[1::2]):
            raw = line[a:b].strip(" \t\r,-*")
            if not raw or raw.lower() in {"sure", "happy to help", "of course"}:
                continue
            pos = base + line.index(raw, a)
            resolved = raw
            if subject:
                resolved = re.sub(r"^(it|they)\b", subject, raw, flags=re.I)
                if VERB.match(raw):
                    resolved = subject + " " + raw
            verb = VERB.search(resolved)
            if verb:
                subject = resolved[:verb.start()].strip()
            result.append(Claim(raw, (pos, pos + len(raw)), resolved))
    return result
