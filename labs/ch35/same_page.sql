-- How many lines are on one page and not on the other? The book of the runs is left out: it tells what was done.
ATTACH 'first_page.duckdb' AS a (READ_ONLY);
ATTACH 'page.duckdb' AS b (READ_ONLY);
SELECT count(*) AS not_the_same
FROM ((FROM a.sales EXCEPT ALL FROM b.sales) UNION ALL (FROM b.sales EXCEPT ALL FROM a.sales));
