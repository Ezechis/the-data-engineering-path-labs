-- Kind rows. One client, one trade, one order, one address, one rate. Everything fits.
INSERT INTO clients VALUES ('0000001', 'Kola Bello', 'Ibadan', 3);
INSERT INTO client_emails VALUES ('0000001', 'kola@example.com');
INSERT INTO securities VALUES ('ALPHACEM', 'Alpha Cement Plc', 'Industrial goods');
INSERT INTO trades VALUES ('T-1', '2026-01-19', '0000001', 'ALPHACEM', 'BUY', 10, 100.00);
INSERT INTO orders VALUES ('O-1', '2026-01-05 09:00:00', '0000001', 'ALPHACEM', 'BUY', 10, NULL, 'APP', NULL);
INSERT INTO fx_rate VALUES ('2026-01-19', 'US DOLLAR', 1449, 1450, 1451);
