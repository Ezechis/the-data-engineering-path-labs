# If the bank's page does not answer

`cbn_history.json` is a short piece of the real list. It has every currency for December 2025, January 2026, and December 2026 up to the 24th. It also has the dollar in each November from 2022 to 2026, because a report in Chapter 25 compares those. That is 844 rates in all. The list was fetched on 26 December 2026 from the page <https://www.cbn.gov.ng/rates/ExchRateByCurrency.html>. No record in it was changed.

Put it where the program would have put the long one:

```
cp $LAB/project/saved/cbn_history.json raw/
```

Every report on January 2026 then prints what the book prints. The counts of all the rates will be far smaller: 844 in place of 63,034. When the bank answers again, delete `raw/cbn_history.json` and run `python src/cbn_history.py`. From Chapter 25 on the program is called `src/fetch_list.py`, and nothing has to be deleted.

The rates are facts that the bank publishes for everybody. The licence of this repository covers the programs and the invented data, and not the bank's page.
