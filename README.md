# The Data Engineering Path: lab files

These are the companion files for *The Data Engineering Path: From First Principles to a Working Platform*. The exercises and the worked answers are in the book. The files here save you typing, and some labs have extra samples to look at.

## Get the files

You do not need an account, and you do not need to know Git.

1. Near the top of this page, click the button marked **Code**.
2. Choose **Download ZIP**. Your browser saves one file.
3. Unpack it. On Windows, right-click the file and choose **Extract All**. On a Mac, double-click it.
4. Open the folder `labs`, and then the folder for your chapter.

Every chapter names its folder in the table on its first page. Chapter 1 says `labs/ch01`, for example.

## What is here

| Chapter | Folder | What you will do | What you need |
| --- | --- | --- | --- |
| 1. Data Around You | [`labs/ch01`](labs/ch01) | Write your first data dictionary | Paper and a pencil |
| 2. The Shapes Data Takes | [`labs/ch02`](labs/ch02) | Decide what to count in ten sources | Paper and a pencil |
| 3. What Data Engineers Actually Do | [`labs/ch03`](labs/ch03) | Keep an inventory of four sources | Paper and a pencil. A web browser if you want the second round |
| 4. Where Data Lives | [`labs/ch04`](labs/ch04) | Design three sets of tables | Paper and a pencil |
| 5. Your First Questions | [`labs/ch05`](labs/ch05) | Ask a table questions in SQL | A web browser |

This is Part 1 of the book. You do not install anything for it. The labs for later chapters will be added as those chapters are finished.

Start with the `README.md` in each folder. A `.md` file is plain text, so Notepad or TextEdit will open it. It is easier to read on this page: click a folder above, and its README appears below the list of files.

## Is the data real?

Almost none of it. The people, companies, trades and prices are synthetic, which means invented for the book. The exceptions are in `labs/ch03`. One file holds six rows copied from the Central Bank of Nigeria's website, with the address and the date. Another describes a real statement by the same bank.

## Take care with spreadsheets

If you double-click a `.csv` file, a spreadsheet program may drop the zeros at the front of a number. Client `0004127` becomes `4127`. Open the file in a text editor to see what is stored. If you do open it in a spreadsheet, close it without saving.

## Found a mistake?

Open the **Issues** tab at the top of this page. Give the chapter, the file and what you saw. You need a free GitHub account for that.

## May I use these files?

Yes. They carry the [MIT licence](LICENSE). You may use, change and share them, in a class or at work, as long as you keep the copyright notice with them. The licence covers the files in this repository. It does not cover the text of the book.

The six rows of real exchange rates in `labs/ch03` are the Central Bank of Nigeria's own figures. That file names the page they came from.
