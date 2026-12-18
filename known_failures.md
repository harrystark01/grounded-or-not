# Expected failures

Run `pytest -rx`. Each ID identifies one strict xfail. Gold labels come from the fixtures, including the synonym probes.

| ID | Input | Gold | Predicted | Cause |
|---|---|---|---|---|
| A01 | Money is sent back in five to seven working days. | SUPPORTED | OFF_TOPIC | No phrase mapping connects money sent back to refunds. |
| A03 | Trials last a fortnight. | SUPPORTED | PARTIAL | The unit grammar does not recognize fortnight. |
| A06 | Damage from water is covered. | CONTRADICTED | PARTIAL | Covered is not paired with excluded. |
| A08 | Delivery takes 3 days on Mars. | UNSUPPORTED | PARTIAL | The location is treated as extra wording instead of a change in applicability. |
| A09 | Repairs are free if already registered. | SUPPORTED | UNCERTAIN | Literal condition comparison treats already as a scope change. |
| A10 | Online services may cancel members. | UNSUPPORTED | PARTIAL | Term matching loses the actor and object of cancel. |
| H09 | Gift cards may be refundable. | UNCERTAIN | CONTRADICTED | May is treated as a modal rather than a hedge before the polarity check. |
| D01 | demos last 14 days | SUPPORTED | UNSUPPORTED | Demos does not match trials despite the normalized duration. |
| D02 | subscribers may cancel online | SUPPORTED | PARTIAL | Subscribers does not match members, leaving an extra subject. |
| D03 | demos last two weeks | SUPPORTED | UNSUPPORTED | Demos does not match trials even with identical duration wording. |
| D04 | tracing is included | SUPPORTED | UNSUPPORTED | Tracing does not match tracking, leaving only included. |
| D05 | protection lasts two years | SUPPORTED | UNSUPPORTED | Protection does not match coverage, leaving only lasts. |
| D06 | proprietors must register online | SUPPORTED | PARTIAL | Proprietors does not match owners despite matching registration terms. |
| D07 | Repairs are gratis if registered | SUPPORTED | PARTIAL | Gratis does not match free despite the preserved condition. |
| H01-S | handling costs $10 | SUPPORTED | UNSUPPORTED | Handling does not match processing, leaving only costs. |
| H02-S | pupils receive a 15% discount | SUPPORTED | PARTIAL | Pupils does not match students despite the matching discount. |
| H03-S | packages must weigh at least two kg | SUPPORTED | UNSUPPORTED | Packages does not match parcels, leaving only weigh. |
