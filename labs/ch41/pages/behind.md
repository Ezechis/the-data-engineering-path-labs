# The letters are leaving more slowly than they are written

**What it means.** The machine sends 60 letters each evening. When more are written, the rest waits
for the next evening, and the oldest go first.

**What it does not mean.** Nothing is broken. No step has failed, and none will.

**In the morning**

1. Look at how many were waiting at the end of each evening:
   `duckdb month.duckdb < sample/queue.sql`. Is it growing, or was it one busy day?
2. *One busy day.* Leave it. It will be gone in two or three evenings.
3. *It is growing.* Then waiting makes it worse. Let the machine send twice in the evening,
   and talk to whoever pays for it.
