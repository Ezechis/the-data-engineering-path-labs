# Which tool we use for what, and why

Written on 25 January 2027. Points from 0 to 3, times the weight.

| What we look at | Weight | Plain Python | pandas | Polars | DuckDB | Why |
| --- | --- | --- | --- | --- | --- | --- |
| Size of the data | 3 | 3 | 0 | 3 | 3 | The year is 4.3 GB. pandas wants it all in memory at once |
| What our people know | 3 | 2 | 1 | 0 | 3 | Everybody here asks in SQL |
| Questions we have already | 2 | 0 | 0 | 1 | 3 | The tables in `models/` are written in SQL |
| Speed | 2 | 0 | 1 | 3 | 2 | Measured with ten days of the list |
| Memory | 2 | 3 | 0 | 2 | 2 | Measured with ten days of the list |
| Other tools take it | 1 | 1 | 3 | 2 | 2 | Charts often begin with pandas, and dbt with DuckDB |
| How we can test it | 1 | 3 | 2 | 2 | 2 | A plain function is tested with a list of three rows |
| **Together** | | **25** | **10** | **25** | **36** | |

**So: DuckDB for questions about tables, and plain Python for what comes in line by line and has to be looked at.**

No single weight between 0 and 9 changes that. What would: a colleague who has worked with Polars for years, or data that must go to a library that wants a pandas table. For drawing charts in a notebook, pandas is fine. Nothing that runs at night depends on a notebook.
