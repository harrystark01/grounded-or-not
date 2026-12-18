# Independent evaluation protocol

Status: awaiting independently written claims. No external score has been measured.

Give the writer only the [refund](../cases/policies/refunds.txt) and [baggage](../cases/policies/baggage.txt) texts and verdict definitions. The writer must label each claim before seeing the code, examples or outputs. Record authorship and publication permission separately without personal data.

Commit the original labels in `cases/external.json` before scoring. Use a JSON array with one object per statement. Each object has a `policy` string (refunds or baggage), an `answer` string and a one-element `gold` array with an uppercase verdict. Include 15–20 refund and 10–15 baggage statements.

Run `python tools/external.py` once and preserve the JSON output with the input commit and dataset hash. Report the two policies separately and pooled. Each input earns one point only for exactly one prediction equal to its label. Empty or split predictions are misses. Recall counts every gold contradiction, including abstentions. A zero denominator is undefined. The external set stays out of the frozen evaluation and CI.

The writer supplies the labels. File validation alone cannot establish independence.
