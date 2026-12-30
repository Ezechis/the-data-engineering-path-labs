-- Open the register. The first line fetches a part of DuckDB, once, and the internet is needed for it.
INSTALL ducklake;
ATTACH 'ducklake:firm.ducklake' AS firm (DATA_PATH 'files', DATA_INLINING_ROW_LIMIT 0);
USE firm;
