# When it rings

At half past seven, `python src/watch.py` asks whether everything is there that should be. The questions are in `checks/watch/`. What it has found stands in `docs/troubles.csv` until it is over, so each trouble is told once.

| | |
| --- | --- |
| **Who is told *now*** | Whoever has the telephone this week. The name is on the wall |
| **Who is told *in the morning*** | Whoever comes in first. It is on the page that lies on the desk at eight |
| **What gets *now*** | Only what becomes worse while everybody is asleep, and only if somebody can do something about it |
| **What the watch must not be** | A step of the evening. If the foreman is off, his steps are off as well. Another program has to begin the watch |

If a page here did not help you, change it on the same day. You are the only one who knows what was missing.

## The evening is not made

**What it means.** It is half past seven, and `docs/runs.csv` has no line for this evening. The other questions were not asked, because without the evening they would all ring.

1. Is the foreman there? `bash flow/foreman.sh diary` shows the evening, with the step that has stopped.
2. *There is no such evening in the diary.* The foreman is off. Begin him: `bash flow/foreman.sh begin`. He makes up by himself what was missed.
3. *A step has stopped.* `docs/evening.md` says what to do.
4. Can it be done by nine? If not, tell the readers that tomorrow's tables will be a day old.

**Do not** make the database again from the beginning. It would not be wrong, but the old one still answers questions, and it is not in your way.

## A branch is quiet

**What it means.** No trade has come from this branch for far longer than is usual for it. Only working days are counted.

**What it does not mean.** Nobody knows yet whether the branch is closed, or the line is dead, or nobody wanted to trade.

1. Phone the branch, and ask one question: "Are you typing in trades?"
2. *Yes.* Then they are not reaching us. Phone whoever looks after the line, and tell the front desk that letters to clients of this branch are late.
3. *No, nobody has come.* Write that down, and look again tomorrow.

**Do not** type the trades in here. They come by themselves when the line is back, and then they are here twice.

**Afterwards.** The office gives the late trades the time at which they came, so the next evening takes them in, and makes their days again. The last line of `docs/runs.csv` names those days. Then look at each of them: `python src/look.py`.

## The rates are old

**What it means.** The newest dollar rate that we have is more than five days old. Reports in dollars stop at that day.

1. Fetch the list again: `python src/fetch_list.py cbn_history`, and then `bash make_db.sh`.
2. Is there still no newer rate in it? Then the Central Bank has not published one. Write that down, and look again tomorrow.

## The watch could not ask

**What it means.** A question in `checks/watch/` cannot be answered any more. Somebody has renamed a table or a column.

1. Read the reason in the message, and mend the question.
2. Ask once more for every evening since the last good look: `python src/watch.py 2027-02-15 --try`.

## Nobody has rung for weeks

That can be good news. Or nobody is looking. The watch prints a line each time, even when it has found nothing. If that line is not on the desk in the morning, begin with this question, before any other.

## In a firm

- Something else than the foreman begins the watch. On Linux, `crontab -e` and this line do it: `30 19 * * 1-5 cd ~/naija-markets && .venv/bin/python src/watch.py $(date +\%F) >> work/watch.txt`
- What has to be told *now* goes to a telephone, and what can wait goes to a page. Here both are printed, because there is nobody to phone.
- The line that the watch prints each time goes to another computer, which rings when it is missing.
