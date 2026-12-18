# Supplemental evaluation protocol

Codex wrote the claims and labels after the engine freeze, with access to the implementation and previous results. These are invented support answers. They are neither customer records nor an independent human benchmark.

The first 20 statements use the [refund policy](../cases/policies/refunds.txt). The next 15 use the [baggage policy](../cases/policies/baggage.txt), a domain outside the original four. Each statement has one gold verdict. A direct conflict takes precedence over incomplete support. A missing qualification or an extra detail on an otherwise supported claim earns PARTIAL. A new assertion about a policy topic earns UNSUPPORTED. The savings claim requires subtracting the two Basic fare prices. The processing hedge leaves the meaning of “extra” unresolved.

Freeze the [inputs](../cases/external.json) in Git before invoking `python tools/external.py`. Save the first JSON output including the input revision and SHA-256. Report both policies separately and pooled. A point requires exactly one prediction equal to the gold label. Zero or multiple predictions count as a miss. Recall includes every gold contradiction, even when the checker abstains.

This evaluation stays separate from the original held-out report, CI replay and expected-failure tests. No relabeling or tuning after scoring.
