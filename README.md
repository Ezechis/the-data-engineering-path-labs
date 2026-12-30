# The Data Engineering Path: lab files

These are the companion files for *The Data Engineering Path: From First Principles to a Working Platform*. The exercises are explained in the book. The files here save you typing, and they let you check your own results against the book's.

## Get the files

**For Part 1 (Chapters 1 to 5)** you do not need an account, and you do not need to know Git.

1. Near the top of this page, click the button marked **Code**.
2. Choose **Download ZIP**. Your browser saves one file.
3. Unpack it. On Windows, right-click the file and choose **Extract All**. On a Mac, double-click it.
4. Open the folder `labs`, and then the folder for your chapter.

**From Chapter 6 on**, you fetch the files with Git, and Chapter 6 explains each word of it:

```
cd ~
git clone https://github.com/Ezechis/the-data-engineering-path-labs.git
```

All later chapters expect them in that place, `~/the-data-engineering-path-labs`. To get corrections and new labs, go there and type `git pull`. If you have changed a file there, `git status --short` names it, and `git restore .` puts the book's version back first.

## What is here

Each folder has a `README.md`. Begin with that one. From Lab 6 on, it says what you need, which folder and which environment to work in, what must match the book, what may differ, and what to do when something goes wrong.

### Part 1. Start Here: Understanding Data

| Chapter | Folder | What you will do | What you need |
| --- | --- | --- | --- |
| 1. Data Around You | [`labs/ch01`](labs/ch01) | Write your first data dictionary | Paper and a pencil |
| 2. The Shapes Data Takes | [`labs/ch02`](labs/ch02) | Decide what to count in ten sources | Paper and a pencil |
| 3. What Data Engineers Actually Do | [`labs/ch03`](labs/ch03) | Keep an inventory of four sources | Paper and a pencil. A web browser if you want the second round |
| 4. Where Data Lives | [`labs/ch04`](labs/ch04) | Design three sets of tables | Paper and a pencil |
| 5. Your First Questions | [`labs/ch05`](labs/ch05) | Ask a table questions in SQL | A web browser |

### Part 2. The Workbench

| Chapter | Folder | What you will do | What you need |
| --- | --- | --- | --- |
| 6. Files, Bytes and the Shell | [`labs/ch06`](labs/ch06) | Give your project a home, and work in a terminal | A terminal. On Windows, the README shows how to get one, called WSL |
| 7. Version Control as a Safety Net | [`labs/ch07`](labs/ch07) | Keep a history, and go back in it | Git |
| 8. Python from Zero | [`labs/ch08`](labs/ch08) | Write a program that counts rates | Python 3.11 or newer |
| 9. Python for Data Work | [`labs/ch09`](labs/ch09) | Write a program that refuses bad files, with tests | Python, and an environment of its own |
| 10. How Data Travels | [`labs/ch10`](labs/ch10) | Fetch a real day from the Central Bank of Nigeria | Python, and the internet |
| 11. A Box for Your Program | [`labs/ch11`](labs/ch11) | Put your program in a container, beside a database | Docker, and 400 MB of downloads. You can leave this one out |

### Part 3. The Relational Core

| Chapter | Folder | What you will do | What you need |
| --- | --- | --- | --- |
| 12. Tables That Keep Their Word | [`labs/ch12`](labs/ch12) | Make tables that refuse nonsense | Python, and a download of about 50 MB |
| 13. Rows You Did Not Mean to Lose | [`labs/ch13`](labs/ch13) | Find the rows that a filter drops | As Lab 12 |
| 14. Putting Tables Together | [`labs/ch14`](labs/ch14) | Put trades beside rates | As Lab 12. The project fetches 8 MB, once |
| 15. Totals You Can Defend | [`labs/ch15`](labs/ch15) | Make totals, and prove them | As Lab 12 |
| 16. Questions in Steps | [`labs/ch16`](labs/ch16) | Compare a day with its neighbours | As Lab 12 |
| 17. Dates, Text and Types | [`labs/ch17`](labs/ch17) | Bring clocks and names in order | As Lab 12 |
| 18. Changing Data Safely | [`labs/ch18`](labs/ch18) | Change rows, and load twice without harm | As Lab 12 |
| 19. Designing Tables | [`labs/ch19`](labs/ch19) | Take a sheet apart into tables | As Lab 12 |
| 20. Indexes, Query Plans and Concurrency | [`labs/ch20`](labs/ch20) | Make a slow question fast | As Lab 12, and 200 MB of disk |
| 21. SQL and Python Together | [`labs/ch21`](labs/ch21) | Write a report that is safe to run | As Lab 12 |
| 22. SQL You Can Trust | [`labs/ch22`](labs/ch22) | Check the answers, and not only the program | As Lab 12 |

### Part 4. What Data Is Made Of

| Chapter | Folder | What you will do | What you need |
| --- | --- | --- | --- |
| 23. Shapes of Data in Depth | [`labs/ch23`](labs/ch23) | Turn documents and wide sheets into rows | As Lab 12, and the internet once |
| 24. Text, Numbers and Time | [`labs/ch24`](labs/ch24) | Read what can be read, and say why not | As Lab 12 |
| 25. File Formats and Schemas | [`labs/ch25`](labs/ch25) | Keep what came, and hold it to an agreement | As Lab 12, and the internet once |

### Part 5. How Machines Keep Data

| Chapter | Folder | What you will do | What you need |
| --- | --- | --- | --- |
| 26. What We Ask of Data Systems | [`labs/ch26`](labs/ch26) | Measure waiting, and write down promises | As Lab 12 |
| 27. Inside a Storage Engine | [`labs/ch27`](labs/ch27) | Build a small store that survives a power cut | As Lab 12 |
| 28. Columns, Compression and Layout | [`labs/ch28`](labs/ch28) | Lay a file down so that little must be read | As Lab 12 |
| 29. Warehouses, Lakes and Object Storage | [`labs/ch29`](labs/ch29) | Make a table out of files, and keep a second copy | As Lab 12, and two terminals |

### Part 6. Modelling for Questions

| Chapter | Folder | What you will do | What you need |
| --- | --- | --- | --- |
| 30. From Questions to Models | [`labs/ch30`](labs/ch30) | Decide what a question means, and what one row is | As Lab 12 |
| 31. Facts and Dimensions | [`labs/ch31`](labs/ch31) | Build a star, and refuse a careless join | As Lab 12 |
| 32. Modelling Change Over Time | [`labs/ch32`](labs/ch32) | Keep January as it was, when a client moves house | As Lab 12 |
| 33. Other Modelling Schools | [`labs/ch33`](labs/ch33) | Put one year into four models, and choose | As Lab 12 |

### Part 7. Pipelines You Can Trust

| Chapter | Folder | What you will do | What you need |
| --- | --- | --- | --- |
| 34. Getting Data In: Batch Ingestion | [`labs/ch34`](labs/ch34) | Ask an office for what is new, and miss nothing | As Lab 12 |
| 35. Idempotent Pipelines | [`labs/ch35`](labs/ch35) | Write a job that may run twice | As Lab 12 |
| 36. Transformation as Code | [`labs/ch36`](labs/ch36) | Let each table say what it needs, with dbt | As Lab 12, and 100 MB of downloads |

### Part 8. Running Unattended

| Chapter | Folder | What you will do | What you need |
| --- | --- | --- | --- |
| 37. Python for Pipelines | [`labs/ch37`](labs/ch37) | Read a list that is larger than the memory | As Lab 12, 110 MB of downloads, and 1 GB of room |
| 38. Orchestration | [`labs/ch38`](labs/ch38) | Build a foreman for an evening, and then take Dagster | Python, 45 MB of downloads, and an environment of its own |
| 39. Engineering Discipline | [`labs/ch39`](labs/ch39) | Put a gate in front of what everybody uses | As Lab 12, Git, and the libraries of Lab 37 |

### Part 9. Knowing When Data Is Wrong

| Chapter | Folder | What you will do | What you need |
| --- | --- | --- | --- |
| 40. Data Quality | [`labs/ch40`](labs/ch40) | Look at a list before anybody uses it, and put aside what is wrong | As Lab 12 |
| 41. Seeing the Pipeline | [`labs/ch41`](labs/ch41) | Ring when it matters, and only then | As Lab 12 |
| 42. Metadata, Lineage and Contracts | [`labs/ch42`](labs/ch42) | Find everybody who hangs on a column before you change it | As Lab 12, and two small libraries |

### Part 10. The Cloud

| Chapter | Folder | What you will do | What you need |
| --- | --- | --- | --- |
| 43. Cloud Foundations | [`labs/ch43`](labs/ch43) | Give each program a card of its own, and find out what a month costs | As Lab 12. No account anywhere |
| 44. Lakehouse Tables | [`labs/ch44`](labs/ch44) | Print a month as it was, take a mistake back, and decide what may be thrown away | As Lab 12, and the internet once, for a part of DuckDB |
| 45. Choosing and Costing Technology | [`labs/ch45`](labs/ch45) | Price a month in three ways, find out what one evening costs, and see a price before you rent | As Lab 12 |

The labs for later chapters are added as those chapters are finished.

### The project

| For | Folder | What it does |
| --- | --- | --- |
| Everybody who has skipped a lab, or wants to begin a step again | [`labs/project`](labs/project) | Gives you the project as it stood at the end of any lab from 7 to 45 |

You can do every lab without the one before it. If you want to go on with the project after a gap, the folder `labs/project` closes the gap for you.

## Does it work on my computer?

The labs from Chapter 6 on were run on Ubuntu 24.04 and on Ubuntu 26.04. From Chapter 12 on, they were also run in Git Bash on Windows. They have not been tried on a Mac yet. The commands that are different there are named in the book and in the READMEs. If one of them fails, please open an issue.

## Is the data real?

Most of it is not. The people, companies, trades, prices and price lists are synthetic, which means invented for the book. These things are real:

- **The public holidays of 2026**, in `labs/ch31` to `labs/ch33` and `labs/ch38`, as the Federal Government declared them.
- **Exchange rates.** They come from the Central Bank of Nigeria's website. `labs/ch03` has six rows, `labs/ch12` two days, `labs/ch14` three months and `labs/ch16` eight days. In your project you fetch the bank's own list.
- **Inflation.** The National Bureau of Statistics works it out, and the Central Bank lists it. `labs/ch23` has 47 months of it.
- **One statement** by the Central Bank, in `labs/ch03`.

Each folder says where its real figures came from, and on which day. They are here so that you can learn with them. For anything that matters, fetch them from the source.

## Take care with spreadsheets

If you double-click a `.csv` file, a spreadsheet program may drop the zeros at the front of a number. Client `0004127` becomes `4127`. Open the file in a text editor to see what is stored. If you do open it in a spreadsheet, close it without saving.

## Found a mistake?

Open the **Issues** tab at the top of this page. Give the chapter, the file and what you saw. You need a free GitHub account for that.

## May I use these files?

Yes. They carry the [MIT licence](LICENSE). You may use, change and share them, in a class or at work, as long as you keep the copyright notice with them. The licence covers the files in this repository. It does not cover the text of the book.

The real exchange rates and inflation figures are not the author's to license. They are the figures of the Central Bank of Nigeria and the National Bureau of Statistics.
