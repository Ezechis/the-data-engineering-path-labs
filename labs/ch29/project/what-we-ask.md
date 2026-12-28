# What we ask of this project

Each line says what is measured, how much is still good, and when it counts. `python src/promises.py` measures them. A promise that is broken stays on this page, with what we are doing about it. Nobody moves a limit to make it look better.

| What | At most | When it counts |
| --- | --- | --- |
| Files in `raw/` that are not as they came | None | Always |
| Making the whole database again from `raw/` | 120 seconds | On Ada's laptop, with nothing else running |
| The slowest report | 1 second | On the same laptop |
| Age of the newest dollar rate | 5 days | On any morning. A weekend and two holidays fit into it |
| Lines of the price lists that nobody could read | 1 in 100 | Over all the lists we have |

## Not kept

- **Unreadable lines, measured on 26 December 2026: 1.7 in 100.** Two lines of 120. Both are in `work/refused.csv`, and the sender has been asked.

## Kept, and checked by hand

- "If this computer is stolen, only what came after the last copy is lost." `python src/second_copy.py check` fetches every file of `raw/`, and names each commit and each file that is only here. It can do that only while the stick is plugged in and its depot is open. So `promises.py` cannot ask, and a person does, every Friday. The way back was tried on 26 December 2026.

## Wanted, and not measured yet

- "The rates of a day are in by the evening." Somebody has to remember to run the program, so nobody can promise it. (Part 8)
- "The second copy is never older than a week." Somebody has to remember the stick. (Part 8)
- "Whoever asks, asks the same database." At the moment only one person asks. (Part 14)
