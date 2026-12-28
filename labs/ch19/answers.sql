-- One way to answer the questions of Lab 19, Part B.

-- Question 1: does each symbol have one company?
SELECT symbol, count(DISTINCT company) AS names, string_agg(DISTINCT company, ' / ' ORDER BY company) AS which
FROM sheet GROUP BY symbol HAVING count(DISTINCT company) > 1;

-- Question 2: each client has one or more telephone numbers
CREATE TABLE client_phones (
    client_no  VARCHAR  NOT NULL REFERENCES clients (client_no),
    phone      VARCHAR  NOT NULL,
    kind       VARCHAR  NOT NULL CHECK (kind IN ('MOBILE', 'HOME', 'WORK')),
    PRIMARY KEY (client_no, phone)
);
SELECT count(*) AS phones FROM client_phones;

-- Question 3: brokers and the languages they speak
CREATE TABLE languages (
    language  VARCHAR  PRIMARY KEY
);
CREATE TABLE broker_languages (
    broker_id  INTEGER  NOT NULL REFERENCES brokers (broker_id),
    language   VARCHAR  NOT NULL REFERENCES languages (language),
    PRIMARY KEY (broker_id, language)
);
INSERT INTO languages VALUES ('English'), ('Hausa'), ('Igbo'), ('Yoruba');
INSERT INTO broker_languages VALUES (1, 'English'), (1, 'Igbo'), (2, 'English'), (2, 'Hausa');
SELECT b.name, b.extension
FROM brokers AS b
JOIN broker_languages AS l ON l.broker_id = b.broker_id
WHERE l.language = 'Hausa';
