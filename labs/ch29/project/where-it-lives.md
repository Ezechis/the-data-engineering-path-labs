# Where everything lives, and why

| What | Where | Why there | If it is lost | Who may see it |
| --- | --- | --- | --- | --- |
| The files as they came | `raw/`, and a second copy in a depot on a memory stick | They cannot be made again | Fetch the second copy: `src/second_copy.py back` | Only we. The list of clients is in it |
| The programs, the rules and these pages | Git, and a bundle beside the second copy | Every change has a reason and a date | Clone the bundle | Anybody. There are no passwords in it |
| The files that were let in | `work/*.parquet` | Quick to read, with the right types | `bash make_db.sh` makes them again | Only we |
| The database | `work/markets.duckdb` | One person asks, and the questions go over many rows | `bash make_db.sh` makes it again | Only we |
| The tables for others | `share/*.parquet`, and in the depot with a stock book | Any program can read them, and a reader never sees half a change | `src/share.py` and `src/publish.py` make them again | The branch, and whoever asks |
| The password of the PostgreSQL trial | `.env`, and nowhere else | It opens something | Make a new one | Ada |

## What we do not have, and why

- **No warehouse.** Everything together is smaller than ten megabytes, and one person asks. Look again when several people ask at the same time, or when it no longer fits on one computer.
- **No cloud.** The depot is a program on this computer, and its folder is on the stick. The programs do not know the difference. Only the address would change. (Part 10)
- **No lock on the stick.** The clients in it are invented. With real ones it would have to be encrypted before it leaves the house. (Part 15)

## The second copy, tried

On 26 December 2026, on an empty folder, with nothing but the stick: the project cloned, 23 files fetched, all as they came, the database made, every report the same. **Try it again** on the first Friday of each month. A copy that nobody has fetched is only a hope.
