-- What does it cost to carry data out? 22 evenings, and the first 100 GB of a month go out for nothing.
-- The prices for one gigabyte are invented: 0.12 dollars into the internet, 0.04 to another region.
WITH ways(way, gb_an_evening, free_gb, a_gb) AS (
    VALUES ('the evening is made beside the depot', 0.0, 0, 0.00),
           ('only the shared files go to Lagos', 0.4, 100, 0.12),
           ('a copy goes to another region', 60.0, 0, 0.04),
           ('all tables go to Lagos, to be made there', 60.0, 100, 0.12)
)
SELECT way, printf('%.0f', 22 * gb_an_evening) AS gb, printf('%.2f', greatest(22 * gb_an_evening - free_gb, 0) * a_gb) AS dollars
FROM ways ORDER BY greatest(22 * gb_an_evening - free_gb, 0) * a_gb;
