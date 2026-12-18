# Grounded or Not
[![Verify](https://github.com/harrystark01/grounded-or-not/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/harrystark01/grounded-or-not/actions/workflows/ci.yml)
Checks individual answer claims against a policy and returns evidence, reasons and heuristic confidence values.
```sh
python -m grounded check policy.txt answer.txt
python -m grounded eval
pytest
```
| Evaluation | Accuracy | Contradiction recall | Abstentions | False support |
|---|---|---|---|---|
| Held-out, token overlap | 17/38 (44.7%) [30.1%, 60.3%] | 0/12 (0.0%) [0.0%, 24.2%] | 0/38 (0.0%) [0.0%, 9.2%] | 9/32 (28.1%) [15.6%, 45.4%] |
| Held-out, rules | 37/38 (97.4%) [86.5%, 99.5%] | 12/12 (100.0%) [75.8%, 100.0%] | 4/38 (10.5%) [4.2%, 24.1%] | 0/32 (0.0%) [0.0%, 10.7%] |
| Adversarial, rules | 4/10 (40.0%) | 3/4 (75.0%) | 1/10 (10.0%) | 0/7 (0.0%) |

Brackets show 95% Wilson intervals for the held-out proportions. With only 12 contradictions, even 12/12 leaves a lower bound of 75.8%. These intervals assume independent trials. Shared policies and repeated wording limit that assumption, and the intervals cannot account for author bias. Run `python tools/intervals.py` to reproduce them.

**Missed contradiction.** The policy excludes water damage. The checker labeled “Damage from water is covered.” PARTIAL instead of CONTRADICTED.

**Development scores are tuned and are not evidence of generalization.** The baseline cannot emit `CONTRADICTED` by construction. Confidence values are heuristic and uncalibrated.

[Three examples](examples/) · [Entry function](grounded/aggregate.py) · [Judge](grounded/judge.py) · [Evaluator](grounded/evaluate.py) · [First run](docs/first.txt)

Each case pairs a policy with an answer that can contain multiple claims. Development has 40 cases (42 claims) and held-out has 37 cases (38 claims). The table scores individual claims.

The same author wrote the rules and the examples. The held-out set shares templates and policies with development. The result measures narrow behavior on these fixtures.

## Supplemental evaluation

Codex wrote and labeled 35 new claims after seeing the code and earlier results. These synthetic cases test different wording and a new policy domain. They do not provide an independent human assessment.

| Policy | Accuracy | Contradiction recall |
|---|---|---|
| Refunds | 11/20 (55.0%) | 2/6 (33.3%) |
| Baggage | 7/15 (46.7%) | 4/5 (80.0%) |
| Overall | 18/35 (51.4%) | 6/11 (54.5%) |

The policy charges $35 online and $50 at the airport for the first checked bag on a Basic fare. The checker flagged the correct $50 airport price as CONTRADICTED and labeled the incorrect $50 online price PARTIAL. It missed which price applies to which channel.

I committed [the inputs](cases/external.json) at [`f70c8ac`](https://github.com/harrystark01/grounded-or-not/commit/f70c8ace584a16e803f271ffa32d4f2df9208515) before the single scored run. The [first report](docs/external-first.json) preserves every prediction and the dataset hash. The [scoring protocol](docs/external.md) and [script](tools/external.py) are separate from the frozen evaluation. No rules or labels changed after scoring.

## Core examples
Python 3.10+ from the repository root. Only the tests need `python -m pip install pytest`.

| Expected | Command |
|---|---|
| Supported | `python -m grounded check policy.txt examples/supported.txt` |
| Unsupported, exit 1 | `python -m grounded check policy.txt examples/unsupported.txt` |
| Supported and partial | `python -m grounded check policy.txt examples/mixed.txt` |

## How it works
```text
policy + answer → split → extract → retrieve → judge → aggregate → render
```
1. Retain offsets and resolve simple pronouns.
2. Capture quantities, units, negation targets, modes and conditions.
3. Rank one or two adjacent clauses using IDF and bigrams.
4. Check ambiguity, predicate agreement, conflicts, missing conditions and extra words.
5. Count verdicts and flag every contradiction. See [design decisions](DESIGN.md).

## What was frozen
The [protocol](docs/protocol.md), labels and four-output [baseline](grounded/baseline.py) were committed at f423abd before the engine. It cannot predict contradictions or abstain, so zero contradiction recall follows by construction. Its overlap thresholds are 0.8 and 0.5, with zero overlap off topic. Both classifiers use identical splits.

I froze the rules at **dcff9ad6767f36547a9dcd726306bc9936e4e90d**. I saw the held-out cases before implementation. I ran the first scored evaluation after committing the ten adversarial probes at a2b5672. No rule changes followed. Replays verify the saved result. A future rule change makes this split contaminated and subsequent results dev-tuned. Git records content and sequence, not proof of unseen data.

```sh
git log --reverse --oneline
git hash-object cases/heldout.json
git diff f423abd HEAD -- cases/dev.json cases/heldout.json grounded/baseline.py
git diff dcff9ad HEAD -- grounded ':!grounded/server.py'
```
Expected blob 10938ec737bfa04656ba1a3839c42e6c51c8bfe6 and two empty diffs. [Freeze record](docs/freeze.txt)

Run `python tools/check_freeze.py` in a full clone. CI checks the held-out blob and engine diff on Python 3.10 and 3.12, then compares the complete evaluation to [the first report](docs/first.txt) after normalizing line endings.

The evaluator pairs ordered verdicts by position and counts surplus or missing claims as errors. Matrix columns follow row order, A means UNCERTAIN and the dash means absent. Each abstention on a true contradiction is a miss. Abstentions use all predictions as denominator. False support uses non-supported gold claims. Macro F1 averages six classes, assigning zero to undefined classes.

The `UNCERTAIN` gold label for “Gift cards may be refundable” is debatable. “May” can signal uncertainty or suggest an exception to the policy’s explicit exclusion. I kept the label unchanged after evaluation to preserve the original held-out score.

## Where it gets it wrong
The adversarial run caught 3/4 contradictions (75.0%). Six inputs fooled the rules.

| Input | Gold → actual | Cause |
|---|---|---|
| Money is sent back in five to seven working days. | Supported → off topic | Missing phrase mappings |
| Trials last a fortnight. | Supported → partial | Unrecognized unit |
| Damage from water is covered. | Contradicted → partial | Missed covered/excluded conflict |
| Delivery takes 3 days on Mars. | Unsupported → partial | Location treated as extra detail |
| Repairs are free if already registered. | Supported → uncertain | Literal condition comparison |
| Online services may cancel members. | Unsupported → partial | Lost actor and object |

The remaining four probes passed. See [all inputs](cases/adversarial.json) and [strict expected failures](known_failures.md). Run `pytest -rx`. The 17 xfails comprise those six, one held-out hedge and ten unseen substitutions.

### Why the 17 expected failures occur

Each [expected failure](known_failures.md) appears once under its primary cause. The IDs match `pytest -rx`.

| Cause | Count | IDs | What went wrong |
|---|---:|---|---|
| Vocabulary gaps | 11 | A01, D01 through D07, H01-S through H03-S | The refund paraphrase and ten substitutions lost a necessary term match. |
| Actor and object | 1 | A10 | The checker lost who could cancel whom. |
| Scope | 1 | A08 | The delivery time matched, but the policy never established delivery to Mars. |
| Condition | 1 | A09 | Adding “already” changed the literal condition string. |
| Unmapped antonyms | 1 | A06 | The checker missed the conflict between “covered” and “excluded.” |
| Time unit | 1 | A03 | The checker could not convert a fortnight to 14 days. |
| Hedge | 1 | H09 | The checker treated “may” as a permission while the label treated it as uncertainty. |

Generated probes take individual supported claims, append an unrelated sentence and reverse that pair. This tests ordering with an independent distractor only. Number edits and negation edits use simple templates. Skipped edits are excluded. Independent replacement lists produced 5/5 in-map passes and 0/10 out-of-map passes across both splits. Some replacements change nuance. The evaluator prints every miss.

**One thing I’d change** is how the checker compares warranty terms. It found the right sentence, “Water damage is excluded,” but labeled “Damage from water is covered” as `PARTIAL`. The checker reads “excluded” as “not included” and misses the conflict because it treats “covered” and “included” as different terms. I’d make that comparison specific to warranty coverage and test it against other meanings, such as “Keep the device covered.”

## CLI and JSON contract v1
`python -m grounded check policy.txt answer.txt --json` prints a single object. Use `-` for either file to read stdin. Exit 1 indicates any CONTRADICTED or UNSUPPORTED claim, 2 indicates usage or file errors, otherwise 0. A zero exit can include partial, uncertain or unrelated material.

- `claims[]` contains claim text, span, verdict, confidence (heuristic 0–1), evidence and evidence_span (both nullable), reason and facts.
- Spans are [start,end) Unicode code point offsets into newline-normalized input. Evidence is a policy substring. Facts contain answer and nullable policy objects with terms, quantities, negative predicate names, modes, condition string and hedge boolean. Quantities are [anchor, bound, normalized value, unit] strings.
- `counts` maps the six verdict names in the matrices to integers. `score` is (supported + half partial) / claim count, rounded to four decimal places or null for no claims. `unsafe` means at least one contradiction.
- `omissions[]` contains text, span and priority. Untouched numeric or negative clauses rank 2, other detected conditions and requirements rank 1. Evidence selection counts as a touch even for a rejected claim. Relevance to a customer's question is unknown.

## Limitations
On a legacy Windows cp1252 console, default text output exits with code 2 and a misleading usage message if the output contains characters outside cp1252. Both `--json` and UTF-8 consoles work for these characters.

## Local UI
Run `python -m grounded serve` and open http://127.0.0.1:8765/. The server accepts JSON requests up to 100000 bytes. For the optional screenshot check, use Chrome and Python Playwright with `python docs/browser.py`. The check exercises three viewport/theme combinations, keyboard filtering, evidence highlighting and sticky positioning on a 32-claim answer. It also captures console errors.

In Results, select **All**, **Contradicted** or **Unsupported**. The score and counts always cover the full answer. When the summary scrolls out of view, the header keeps the score and contradiction count visible. Focus or hover a claim to highlight its evidence in the policy. Full accessibility conformance has not been audited.

[Light](docs/light.png) · [Dark](docs/dark.png) · [Mobile](docs/mobile.png)

<img src="docs/light.png" width="440" alt="Light policy review"><img src="docs/dark.png" width="440" alt="Dark policy review"><img src="docs/mobile.png" width="210" alt="Mobile review">

## How I used Codex
I used Claude to draft the brief and review the output. Codex proposed a staged build. I pushed back on sample size, abstention scoring, baseline integrity, circular synonym tests and evidence for the freeze. I required at least five gold claims per verdict, at least ten contradictions, raw denominators and a separate adversarial report. Codex generated the code, fixtures, tests and documentation and ran the checks.

## Verification
The transcript below comes from a fresh GitHub clone of [`0bec290`](https://github.com/harrystark01/grounded-or-not/commit/0bec290f9b264e30ddd3a8f23d5280ba56cb3c58) using Python 3.11.15. This revision includes the supplemental results, sticky summary and verdict filters. The transcript covers the three core commands only. Each command’s exit code follows its output.

[Compare the tested revision with the current branch](https://github.com/harrystark01/grounded-or-not/compare/0bec290...main) or [see the latest CI runs on `main`](https://github.com/harrystark01/grounded-or-not/actions/workflows/ci.yml?query=branch%3Amain).

<details><summary>Raw output of all three commands</summary>

```text
$ python -m grounded check policy.txt answer.txt
SUPPORTED [0.9] Gift cards are not refundable
  Matching terms, polarity, quantities and scope
  Evidence: Gift cards are not refundable
PARTIAL [0.85] Exchanges are free
  Missing condition: only for members
  Evidence: Exchanges are free only for members
Score: 0.75 | Unsafe: False
Untouched: Returns are allowed within 30 days if unused
Untouched: Refunds take 5-7 business days
Untouched: Processing costs $10
Untouched: Receipts are required
exit 0
$ python -m grounded eval
dev baseline
gold/pred     S  C  P  U  O  A  -   precision        recall
SUPPORTED    11  0  3  0  0  0  0   11/20 (55.0%)    11/14 (78.6%)
CONTRADICTED  4  0  6  1  0  0  0   0/0 (n/a)        0/11 (0.0%)
PARTIAL       4  0  1  0  0  0  0   1/13 (7.7%)      1/5 (20.0%)
UNSUPPORTED   0  0  0  4  0  0  0   4/5 (80.0%)      4/4 (100.0%)
OFF_TOPIC     0  0  0  0  4  0  0   4/4 (100.0%)     4/4 (100.0%)
UNCERTAIN     1  0  3  0  0  0  0   0/0 (n/a)        0/4 (0.0%)
NONE          0  0  0  0  0  0  0   0/0 (n/a)        0/0 (n/a)
accuracy 20/42 (47.6%)  macro F1 0.441
abstain 0/42 (0.0%)  false support 9/28 (32.1%)

dev rules
gold/pred     S  C  P  U  O  A  -   precision        recall
SUPPORTED    14  0  0  0  0  0  0   14/14 (100.0%)   14/14 (100.0%)
CONTRADICTED  0 11  0  0  0  0  0   11/11 (100.0%)   11/11 (100.0%)
PARTIAL       0  0  5  0  0  0  0   5/5 (100.0%)     5/5 (100.0%)
UNSUPPORTED   0  0  0  4  0  0  0   4/4 (100.0%)     4/4 (100.0%)
OFF_TOPIC     0  0  0  0  4  0  0   4/4 (100.0%)     4/4 (100.0%)
UNCERTAIN     0  0  0  0  0  4  0   4/4 (100.0%)     4/4 (100.0%)
NONE          0  0  0  0  0  0  0   0/0 (n/a)        0/0 (n/a)
accuracy 42/42 (100.0%)  macro F1 1.000
abstain 4/42 (9.5%)  false support 0/28 (0.0%)

append 14/14 (100.0%) skipped 0
reorder 14/14 (100.0%) skipped 0
in-map 4/4 (100.0%) skipped 10
number 7/7 (100.0%) skipped 7
negation 14/14 (100.0%) skipped 0
out-of-map 0/7 (0.0%) skipped 7
out-of-map miss: demos last 14 days
out-of-map miss: subscribers may cancel online
out-of-map miss: demos last two weeks
out-of-map miss: tracing is included
out-of-map miss: protection lasts two years
out-of-map miss: proprietors must register online
out-of-map miss: Repairs are gratis if registered

heldout baseline
gold/pred     S  C  P  U  O  A  -   precision        recall
SUPPORTED     6  0  0  0  0  0  0   6/15 (40.0%)     6/6 (100.0%)
CONTRADICTED  4  0  8  0  0  0  0   0/0 (n/a)        0/12 (0.0%)
PARTIAL       3  0  2  0  0  0  0   2/13 (15.4%)     2/5 (40.0%)
UNSUPPORTED   0  0  0  5  0  0  0   5/6 (83.3%)      5/5 (100.0%)
OFF_TOPIC     0  0  0  1  4  0  0   4/4 (100.0%)     4/5 (80.0%)
UNCERTAIN     2  0  3  0  0  0  0   0/0 (n/a)        0/5 (0.0%)
NONE          0  0  0  0  0  0  0   0/0 (n/a)        0/0 (n/a)
accuracy 17/38 (44.7%)  macro F1 0.432
abstain 0/38 (0.0%)  false support 9/32 (28.1%)

heldout rules
gold/pred     S  C  P  U  O  A  -   precision        recall
SUPPORTED     6  0  0  0  0  0  0   6/6 (100.0%)     6/6 (100.0%)
CONTRADICTED  0 12  0  0  0  0  0   12/13 (92.3%)    12/12 (100.0%)
PARTIAL       0  0  5  0  0  0  0   5/5 (100.0%)     5/5 (100.0%)
UNSUPPORTED   0  0  0  5  0  0  0   5/5 (100.0%)     5/5 (100.0%)
OFF_TOPIC     0  0  0  0  5  0  0   5/5 (100.0%)     5/5 (100.0%)
UNCERTAIN     0  1  0  0  0  4  0   4/4 (100.0%)     4/5 (80.0%)
NONE          0  0  0  0  0  0  0   0/0 (n/a)        0/0 (n/a)
accuracy 37/38 (97.4%)  macro F1 0.975
abstain 4/38 (10.5%)  false support 0/32 (0.0%)
Gift cards may be refundable. | UNCERTAIN -> CONTRADICTED

append 6/6 (100.0%) skipped 0
reorder 6/6 (100.0%) skipped 0
out-of-map 0/3 (0.0%) skipped 3
number 6/6 (100.0%) skipped 0
negation 6/6 (100.0%) skipped 0
in-map 1/1 (100.0%) skipped 5
out-of-map miss: handling costs $10
out-of-map miss: pupils receive a 15% discount
out-of-map miss: packages must weigh at least two kg

adversarial rules
gold/pred     S  C  P  U  O  A  -   precision        recall
SUPPORTED     0  0  1  0  1  1  0   0/0 (n/a)        0/3 (0.0%)
CONTRADICTED  0  3  1  0  0  0  0   3/3 (100.0%)     3/4 (75.0%)
PARTIAL       0  0  1  0  0  0  0   1/5 (20.0%)      1/1 (100.0%)
UNSUPPORTED   0  0  2  0  0  0  0   0/0 (n/a)        0/2 (0.0%)
OFF_TOPIC     0  0  0  0  0  0  0   0/1 (0.0%)       0/0 (n/a)
UNCERTAIN     0  0  0  0  0  0  0   0/1 (0.0%)       0/0 (n/a)
NONE          0  0  0  0  0  0  0   0/0 (n/a)        0/0 (n/a)
accuracy 4/10 (40.0%)  macro F1 0.198
abstain 1/10 (10.0%)  false support 0/7 (0.0%)
Money is sent back in five to seven working days. | SUPPORTED -> OFF_TOPIC
Trials last a fortnight. | SUPPORTED -> PARTIAL
Damage from water is covered. | CONTRADICTED -> PARTIAL
Delivery takes 3 days on Mars. | UNSUPPORTED -> PARTIAL
Repairs are free if already registered. | SUPPORTED -> UNCERTAIN
Online services may cancel members. | UNSUPPORTED -> PARTIAL
exit 0
$ pytest
..............................................................x.x..x.xxx [ 75%]
xxxxxxxxxxx............                                                  [100%]
78 passed, 17 xfailed in 1.47s
exit 0
```
</details>
