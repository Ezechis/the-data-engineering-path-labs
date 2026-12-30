# Can this evening be true?

Every program has done its work, and nothing has stopped. That says nothing about the numbers. So somebody looks at them before anybody uses them: `python src/look.py 2027-02-01`. The foreman does it every evening, after `database` and `market`, and before `our_part`.

| Question | It compares | If the answer is not empty |
| --- | --- | --- |
| 1. Is the list there? | The evening with the exchange's totals | hold back |
| 2. Is it as long as usual? | This list with the lists of the last 30 days | hold back |
| 3. Is every share there? | This list with the last one | say so |
| 4. Did we pay what everybody paid? | Our own trades with the exchange's list | hold back |
| 5. Can we have dealt in so much? | Our own trades with the exchange's list | hold back |
| 6. Has a client two numbers? | The clients with each other | say so |
| 7. Has somebody asked about the lines put aside? | `raw/market_aside/` with `docs/put-aside.csv` | say so |

The questions are in `checks/evening/`, one file for each. A new one is a new file, and `src/look.py` need not be changed.

## Held back

`our_part` has not been worked out for this evening, and nobody gets a number.

1. Read what was found. It names the share, and both numbers.
2. Ask the sender. Do not change anything in `raw/`.
3. If a better list comes, take it in like the first one. It becomes copy 2, and copy 2 counts.
4. Look again. When the exit code is 0, open the run on the foreman's page, and choose "Re-execute from failure".

## Only said

The evening went on. Two clients with one name in one city may be one person, or father and son. A person finds out, and nobody joins them by a program.

A line that was put aside needs an answer within a week. Ask the exchange, and write the answer into `docs/put-aside.csv`: the day, the number of the line, who asked, and what was said.

## The limits

60 per cent, 200 per cent, 5 per cent and 7 days are our own choice, made in February 2027 from ten evenings. Nobody moves one so that an evening passes. If a question rings often and is never right, change the question.
