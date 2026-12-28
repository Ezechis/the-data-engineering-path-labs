# How fast is it, and does it matter?

**Decision, 26 December 2026: no index.** The largest table has 63,034 rows, and nobody waits for a report.

**Look again** when a report takes longer than one second. Run `python src/how_long.py` and compare it with the lines below. If one is slow, look at its plan with `EXPLAIN ANALYZE` before you change anything.

Measured on Ada's laptop, on the day of the decision:

