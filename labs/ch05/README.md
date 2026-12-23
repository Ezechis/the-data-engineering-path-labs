# Lab 5 — Your first questions

In this lab you make a small table of the brokerage's trades in DuckDB, run the chapter's questions, and check every answer. Then you write five questions of your own.

Time: about one hour, and 45 minutes for the Part 1 challenge.

**Every trade here is synthetic**: invented for this book. The clients and companies are not real, and the prices are not real NGX prices.

## What is here

| File | What it holds |
| --- | --- |
| `setup.sql` | Step A makes the `trades` table. Step B puts 24 trades from January 2026 into it |
| `queries.sql` | The chapter's questions, in order, as steps 1 to 22. Steps 19 to 22 belong to the second reading |
| `break_it.sql` | The three break-it experiments |
| `expected_output.txt` | What each step and each experiment should print |
| `answers.sql` | One way of answering the five questions. Do not open it until you have finished |
| `tailor.sql` | The Part 1 challenge: the tailor's two tables, the two questions, and the correction |

Everything in these files is also printed in the chapter. They save you some typing.

The 24 trades agree with the six in `labs/ch01/data/trades.csv`, which are the first six of the same month. This table leaves out two of that file's nine fields, `settled_on` and `note`.

## Choose your route

Both routes use DuckDB version **2.0.1**. The answers are the same on both.

### Route A: in your browser, nothing to install

1. Open <https://shell.duckdb.org> in a browser tab. Wait until it prints `DuckDB v2.0.1` and the prompt `memory D`. The first visit can take half a minute. If it prints a different version, make a note of it: small differences in the output are then possible.
2. Copy Step A from `setup.sql`, or from the chapter. Click in the shell, paste, and press Enter. Then do the same with Step B.
3. Your table lives in the browser tab. If you close or reload the tab, it is gone, and you repeat step 2.

### Route B: the DuckDB program on your computer

1. Go to the DuckDB installation page, <https://duckdb.org/docs/2.0/installation>. Choose **Command Line Interface (CLI)**, your platform, and **2.0.1 (LTS)**, and follow the instructions shown there. On Windows, DuckDB also needs the Microsoft Visual C++ Redistributable, which the page links to.
2. Open a terminal in this lab folder and start DuckDB by typing `duckdb` and pressing Enter. You will learn about terminals in Chapter 6. For now, the installation page shows how to open one.
3. At DuckDB's prompt, type `.read setup.sql` and press Enter.
4. To leave DuckDB, type `.quit`.

What differs between the routes:

- The browser's prompt is `memory D`, and the program's prompt is `D`.
- The program can read files straight from your computer.
- Every result table is drawn identically on both routes.
- Error messages are laid out differently. The browser puts the kind of error, such as `Binder Error:`, on a line of its own. The program puts the kind and the message on one line, and points to the place in a `Parser Error` as well. The end of `expected_output.txt` shows the program's versions.
- `.read queries.sql` stops at the first error, which is step 13. Run the steps one at a time.

`expected_output.txt` was captured from the browser and checked against the program, both at version 2.0.1.

## What to do

1. **Make the table and check it.** Run Step A, then Step B, then step 3 of `queries.sql`. It must print 24. If it does not, look at "If you got stuck" in section 5.3.
2. **Run the steps.** Work through steps 1 to 18 beside the chapter, one at a time. You may copy them or type them. Typing teaches you more. Compare each answer with `expected_output.txt`. Steps 13 and 15 are meant to fail, and step 16 is meant to find nothing.
3. **Answer the five questions.** For each one in the chapter, first write down the number of rows you expect, the first row, and what one row will mean. Then write the query, run it and compare.
4. **Break it on purpose.** Do the three experiments. Write down what you expected before each run.
5. **Take the Part 1 challenge** at the tailor's shop, on paper first.

## Done when

- [ ] Step 3 prints 24, and steps 1 to 18 match `expected_output.txt`
- [ ] Each of your five queries has a written prediction, and you have checked it
- [ ] You have written down the result of each experiment, and why it happened
- [ ] You can say whom the tailor should call, and what you would check first
