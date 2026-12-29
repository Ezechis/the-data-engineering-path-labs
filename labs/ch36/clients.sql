-- Write the list of clients over, with the one of an evening. $evening is set on the command line.
CREATE OR REPLACE TABLE clients AS
SELECT * REPLACE (seen_on::TIMESTAMP AS seen_on)
FROM read_csv('data/clients/' || getvariable('evening') || '.csv', all_varchar = true);
