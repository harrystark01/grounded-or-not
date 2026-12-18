# Decision log

I used short policy clauses as the unit of evidence. A sentence can contain two claims with different verdicts. The splitter keeps offsets into the original text even when it resolves a pronoun. Its small verb list misses unfamiliar constructions.

A lexical retriever ranks individual clauses and adjacent pairs. Overlap is useful for finding evidence but a single changed digit can reverse the conclusion. Frames keep a quantity next to its preceding content term and keep negation next to the following predicate. This approximation is cheap to inspect. It cannot reliably distinguish actor from object.

Rules fit the offline standard-library constraint. Embeddings would require separate model assets and a similarity threshold would still need a decision about conflicts. UNCERTAIN makes conflicting evidence, hedging and weak coverage visible. An abstention costs a miss on every gold contradiction.

I kept the baseline frozen even though its four possible outputs make contradiction recall zero by construction. Accuracy and false support add more context. The adversarial set tests weaknesses deliberately and has a different distribution from the main split. Its score is an engineering diagnostic.

The safety flag is independent of the score. Omissions identify untouched clauses containing hard facts. They cannot establish that a fact was required for the customer's question.
