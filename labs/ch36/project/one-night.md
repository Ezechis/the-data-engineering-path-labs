# One night's work

| | |
| --- | --- |
| **What it does** | Takes in what the office has answered and is not in yet, writes down which days this touches, and lets dbt make the tables again. The two large ones are made again only for those days |
| **How to start it** | `bash ask_office.sh` at five, and then `bash night.sh 2027-01-15`, with the evening that it is for |
| **How often** | As often as you like. If nothing is new, nothing changes |
| **Who asks the clock** | Only `ask_office.sh`, because one can ask the office only about now. The night is told its evening |
| **Where it writes down what it did** | `docs/runs.csv`, one line for each run |

## If a night was missed

Look into `docs/runs.csv` for the last evening that has a line. Then run each evening after it, or only the last one: it takes everything in that has come until then. If nobody asked the office on that evening, nothing is lost either. The next question reaches back to the last answer that we have.

## If it was refused

The old database is still there, and answers questions. Read the reason.

- **dbt says `FAIL`.** A table is not what `models/about.yml` says of it. The line names the check, and `target/compiled` has the question that it asked. Everything that hangs on that table was not made.
- **An answer is no good.** Write it into `docs/set-aside.txt`, ask the office again, and run the night again.
- **A trade has another client or another share, or there is a client whom we do not know.** Bring the new list of clients into `raw/`, and make everything again: `bash make_db.sh`.

## The short way and the long way

`night.sh` changes only what an evening touches. `make_db.sh` makes every table from `raw/`. They must give the same rows. **Every Friday** we do both, and `python src/same.py` lays them side by side. If they ever differ, the long way is right, and there is a fault in the short one.

New lists of clients, prices, rates and notes come in with `make_db.sh`. `night.sh` knows only the office's answers.
