# Before evaluation
Gold units are ordered claims. Missing predictions count as misses, extras as false positives.
Both methods receive the same split text. The baseline uses unweighted distinct token coverage.
Contradiction recall = true positive contradictions / all gold contradictions, including abstentions.
Abstentions = all UNCERTAIN predictions / all predictions. Gold UNCERTAIN means ambiguity is expected.
False support = incorrect SUPPORTED predictions / all predictions aligned to non-supported gold labels.
Freeze engine and thresholds in git before scoring heldout. Replay is permitted for verification.
After any subsequent rule change label scores dev-tuned and heldout contaminated.
Development and heldout share policies and author. No external validity assumed.
