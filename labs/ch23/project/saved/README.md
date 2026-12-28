# If the bank's page does not answer

`cbn_inflation.json` is a short piece of the real list: January 2023 to November 2026, 47 months. The list was fetched on 26 December 2026 from the page <https://www.cbn.gov.ng/rates/inflrates.html>. The National Bureau of Statistics works the figures out. No record in it was changed.

Put it where the program would have put the long one:

```
cp $LAB/project/saved/cbn_inflation.json raw/
```

You will have 47 months and 376 figures in place of 287 and 2,296. When the bank answers again, delete `raw/cbn_inflation.json` and run `python src/cbn_inflation.py`. From Chapter 25 on the program is called `src/fetch_list.py`, and nothing has to be deleted.

The figures are facts that the bank publishes for everybody. The licence of this repository covers the programs and the invented data, and not the bank's page.
