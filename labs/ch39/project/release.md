# Which version works tonight, and how do we get back?

A version that is used has a name: the day on which it was let out. `git tag` shows all of them, and `git describe --tags` says where this folder stands.

## Letting one out

1. `main` is green. The gate has seen to that.
2. Go through the three questions below. If the third answer is long, wait until tomorrow morning. Not on a Friday afternoon.
3. `git tag 2027-02-01`, and `git push origin 2027-02-01`.
4. Stop the foreman, `git switch --detach 2027-02-01`, and begin it again. (On one computer, desk and night share this folder. Go back to `main` before you work on something: `git switch main`.)
5. On the next morning, look at the diary.

## The way back

| What | How | How long |
| --- | --- | --- |
| The programs | The tag before this one, as in step 4 | Seconds |
| The tables | `bash make_db.sh`, and then `bash night.sh` for each evening that the wrong version has done. Every evening may be done twice | Minutes |
| What has left the house | Tables in `share/`, pages, letters, a number that somebody has said aloud. No command brings them back. Write down who has them, and phone | As long as it takes |
