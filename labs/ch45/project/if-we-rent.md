# If we rent something one day

Nothing is rented yet. This page is for the evening on which somebody says, "Let us take a computer in the cloud, only for a week."

## What we would rent first, and what we would not

| What | Rent it? | Why |
| --- | --- | --- |
| Room for the second copy | First | It gets out of town, and it costs little: the copy is smaller than ten megabytes |
| A computer for the evening | Not yet | The evening takes some minutes, and the one under the desk does it. Look again when the desk is not enough, or when nobody can come to it |
| A warehouse | No | One person asks |

## What we have decided, and what would change it

Decided on 17 February 2027. **We rent nothing yet.**

| | |
| --- | --- |
| **What it would cost** | `docs/what-it-costs.md`: about one dollar a month. So money is not the reason |
| **The reason** | The list of clients is in the second copy, and nobody has said yes to another country. The tables for others could go today, but nobody outside the house has asked for them |
| **What we considered** | The stick across town, which we have. A depot in Cape Town. A computer there for the evening as well |
| **How we would get out again** | Everything is Parquet, plain files and Git. We would fetch it back with the program that brought it, `src/second_copy.py back`, in an afternoon |
| **Look again** | When somebody has said yes, in `rent/yes.csv`. When the second copy or the evening reaches the numbers at the end of `docs/what-it-costs.md`. Otherwise in a year |

What we would take first stands in `rent/wanted.toml`, in words that a program can read. `python src/wish.py` says what is wrong with it, and the gate asks the same.

## Before the first day

1. **Whose name is on it?** The first card may do everything. Put it into an envelope, and use it for nothing but making the others.
2. **Which cards?** Those in `rights/`. They are written in the landlord's language already. Only the names of the depots change.
3. **How much a month?** Five dollars. The number stands in `rent/wanted.toml`. Set the warning at half of it, and send it to an address that two people read.
4. **What is each thing for, and who answers for it?** Both stand in `rent/wanted.toml`, and without them `src/wish.py` says no.
5. **In which country?** See below.

## What may leave the country

| What | May it leave? | Who has said so, and when |
| --- | --- | --- |
| `share/`: rates, prices, inflation, months of the branches | Yes. There is nobody in it | |
| `raw/` and the second copy | Not without a yes. The list of clients is in it | Nobody yet |
| The programs and these pages | Yes. There are no passwords in them | |

The clients of this project are invented, so for us it is an exercise. With real ones it is the law, and the person to ask is whoever looks after data protection. (Chapter 60)
