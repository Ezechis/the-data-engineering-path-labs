-- Lay the store that was filled night by night beside the one that was made anew.
ATTACH 'by_night.duckdb' AS by_night (READ_ONLY);
ATTACH 'store.duckdb' AS anew (READ_ONLY);

SELECT 'sales_lines' AS "table",
       (SELECT count(*) FROM anew.sales_lines) AS rows,
       (SELECT count(*) FROM (FROM by_night.sales_lines EXCEPT ALL FROM anew.sales_lines)) AS only_by_night,
       (SELECT count(*) FROM (FROM anew.sales_lines EXCEPT ALL FROM by_night.sales_lines)) AS only_anew
UNION ALL
SELECT 'sales_page', (SELECT count(*) FROM anew.sales_page),
       (SELECT count(*) FROM (FROM by_night.sales_page EXCEPT ALL FROM anew.sales_page)),
       (SELECT count(*) FROM (FROM anew.sales_page EXCEPT ALL FROM by_night.sales_page))
UNION ALL
SELECT 'app_page', (SELECT count(*) FROM anew.app_page),
       (SELECT count(*) FROM (FROM by_night.app_page EXCEPT ALL FROM anew.app_page)),
       (SELECT count(*) FROM (FROM anew.app_page EXCEPT ALL FROM by_night.app_page));
