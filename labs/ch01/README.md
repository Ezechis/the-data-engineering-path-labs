# Lab 1 — Write your first dictionary

This lab has no code and nothing to install. You will write a **data dictionary**: a document that explains a dataset and its fields, so that somebody else can use it without asking you.

There are two parts. The first belongs to the first reading of Chapter 1, and it is all you need before Chapter 2. The second belongs to the second reading.

Time: about 45 minutes for the parcels, and about one hour for the extended lab.

**Every file here is synthetic**: invented for this book. The people, companies, parcels and prices are not real.

## What is here

| File | What it holds | Used in |
| --- | --- | --- |
| `data/parcels.csv` | Three parcels from a delivery business in Enugu | Lab 1 |
| `data/practice-rates.csv` | Two invented exchange rates | Extended lab |
| `data/trades.csv` | Six trades at the brokerage | Extended lab, and Chapter 2 |
| `data/clients.csv` | Three clients of the brokerage | Extended lab |
| `data/client.json` | One client's record from the website | Chapter 2 |
| `answers.md` | The worked answers. Do not open it until you have finished | Both |

Later chapters use the trades and the clients again, so keep these files as they are.

## You do not need the files

Everything in the files is also printed in the chapter. You can do the whole lab with a pencil and paper.

If you want to see the files as well, open them in a **text editor**, such as Notepad on Windows or TextEdit on a Mac. A text editor shows you exactly what is stored.

> **Take care with a spreadsheet.** If you double-click `parcels.csv`, a spreadsheet program may show parcel `00081` as `81`. It has read the parcel number as an amount and dropped the zeros. The file itself is unharmed as long as you close it without saving. Section 1.7 explains why this matters.

## Lab 1: the parcels

1. Take a sheet of paper and turn it sideways. Draw four columns, headed "Field", "Meaning", "Unit or form" and "What a blank means".
2. Above the headings, finish the sentence "One record stands for one …". Write down who supplied the details and which day the list covers.
3. Fill in one line for each of the four fields: parcel number, area, charge, and delivered at.
4. Answer the three questions in the chapter. How much has the shop charged altogether? How much has it charged for parcels already delivered? Who would you ask before filling the last box?
5. Do the three break-it experiments, and write down what each one changed.
6. Compare your work with the worked answers in the chapter.

In the file, the fields have short names: `parcel_no`, `area`, `charge_ngn` and `delivered_at`. The times use the 24-hour clock.

### Done when

- [ ] Your page says what one record stands for, who supplied it, and which day it covers
- [ ] Every field has a meaning, a unit or form, and a meaning for a blank
- [ ] You have both totals, and you can say why they differ
- [ ] Somebody else could follow your page without asking you a question

## Extended lab: the brokerage

Do this part after the second reading.

1. Read the trades dictionary printed in the chapter, one line at a time, beside `trades.csv`. Find a blank in the file, and use the dictionary to say what it means.
2. Write a dictionary for `clients.csv`, using the same four headings. Two of its three dates of birth are blank. Say what each blank means.
3. Write a dictionary for `practice-rates.csv`. Put the source and the collection date in the sentence about the whole dataset: a colleague at the practice desk supplied the file, and you collected it on Monday 19 January 2026.
4. Now open `answers.md` and compare. Where you differ, write down which of you is right and why. Disagreeing with the key for a good reason is a good outcome.

### Done when

- [ ] You have used the trades dictionary to explain at least one blank
- [ ] Your client dictionary tells the two blank dates of birth apart
- [ ] Your rates dictionary keeps the day a rate describes apart from the day the file was collected
- [ ] You have compared your work with `answers.md` and recorded every difference with a reason

Keep all three dictionaries, and the one you wrote for the parcels. Lab 2 adds a line to it.
