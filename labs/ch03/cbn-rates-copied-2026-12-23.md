# A copy of the Central Bank's rate table, with its date

These figures are **real**. They are kept because the page they came from changes every working day.

| Question | Answer |
| --- | --- |
| Publisher | Central Bank of Nigeria |
| Address | <https://www.cbn.gov.ng/rates/ExchRateByCurrency.html> |
| Day it was read | 23 December 2026 |
| One record stands for | One trading day |
| Unit | Naira for one US dollar |
| Note under the table | "NFEM rate is derived at Volume Weighted Average and stands as the official exchange rate for the day." |

| Date | NFEM rate | Highest rate | Lowest rate | Closing rate | Simple average rate |
| --- | --- | --- | --- | --- | --- |
| 22 December 2026 | 1,398.5854 | 1,403.0000 | 1,397.5100 | 1,403.0000 | 1,399.8489 |
| 21 December 2026 | 1,398.6925 | 1,400.0000 | 1,397.0000 | 1,399.5000 | 1,398.5652 |
| 18 December 2026 | 1,396.9884 | 1,400.0000 | 1,391.8000 | 1,399.0000 | 1,398.3547 |
| 17 December 2026 | 1,396.7147 | 1,399.0000 | 1,390.0000 | 1,397.5000 | 1,397.0493 |
| 16 December 2026 | 1,399.3812 | 1,405.7000 | 1,393.0100 | 1,393.0100 | 1,399.2517 |
| 15 December 2026 | 1,398.6756 | 1,408.0000 | 1,395.0100 | 1,405.0000 | 1,399.9601 |

The page has four more columns, for turnover and the number of deals. They are left out here. It shows ten days at a time, and the older days are on its later pages.

**What a program would find.** When the page first arrives, it holds the headings and no rates. A small program inside the page then fetches the rates and fills the table in. This was checked on the same day: the page as it first arrives contains the words "NFEM Rate" and does not contain `1,398.5854`. A tool that saves only that first page saves an empty table.
