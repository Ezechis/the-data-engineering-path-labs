-- The newest version names a list of lists, and those name the papers. Both are Avro files.
INSTALL avro;
LOAD avro;
SET VARIABLE register = (SELECT max(file) FROM glob('iceberg/firm/trades/metadata/*.metadata.json'));
SET VARIABLE list = (SELECT max_by(s."manifest-list", s."sequence-number") FROM (SELECT unnest(snapshots) AS s FROM read_json(getvariable('register'))));
SET VARIABLE lists = (SELECT list(manifest_path ORDER BY sequence_number) FROM read_avro(getvariable('list')));
SELECT parse_filename(data_file.file_path)[-12:] AS paper, data_file.record_count AS trades
FROM read_avro(getvariable('lists')) ORDER BY paper;
