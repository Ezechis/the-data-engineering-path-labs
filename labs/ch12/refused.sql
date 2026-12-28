-- Lab 12: rows that the tables must refuse. Every one of these is an error on purpose.

-- Refused 1: a number that is taken
INSERT INTO clients VALUES ('0013350', 'Bola Ade', 'Lagos', 1);

-- Refused 2: a client with no name
INSERT INTO clients VALUES ('0091408', NULL, 'Lagos', 1);

-- Refused 3: a risk profile that does not exist
INSERT INTO clients VALUES ('0091408', 'Bola Ade', 'Lagos', 7);

-- Refused 4: a word where a number belongs
INSERT INTO clients VALUES ('0091408', 'Bola Ade', 'Lagos', 'cautious');

-- Refused 5: a trade for a client who is not in the register
INSERT INTO trades VALUES ('T-1025', '2026-02-02', '0099999', 'BETAOIL', 'BUY', 100, 98.20);

-- Refused 6: a day that is not in the calendar
INSERT INTO trades VALUES ('T-1025', '2026-02-30', '0004127', 'BETAOIL', 'BUY', 100, 98.20);

-- Refused 7: a client who still has trades
DELETE FROM clients WHERE client_no = '0004127';
