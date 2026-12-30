-- The register of an Iceberg table is a file. This is the newest one, opened as any other JSON.
SET VARIABLE register = (SELECT max(file) FROM glob('iceberg/firm/trades/metadata/*.metadata.json'));
SELECT s."sequence-number" AS version, s.summary.why AS why, s.summary."total-data-files" AS papers, s.summary."total-records" AS trades
FROM (SELECT unnest(snapshots) AS s FROM read_json(getvariable('register'))) ORDER BY version;
-- A name for a version.
SELECT 'closed-2027-01' AS name, refs."closed-2027-01"."type" AS kind, s."sequence-number" AS version
FROM (SELECT refs, unnest(snapshots) AS s FROM read_json(getvariable('register'))) WHERE s."snapshot-id" = refs."closed-2027-01"."snapshot-id";
-- The seventh column, in both descriptions of the table.
SELECT description, f.id AS number, f.name AS name
FROM (SELECT d."schema-id" AS description, unnest(d.fields) AS f FROM (SELECT unnest(schemas) AS d FROM read_json(getvariable('register'))))
WHERE f.id = 7 ORDER BY description;
