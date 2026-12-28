-- Fill the project's tables. Clients and companies first, because the others point at them.
-- The rates come from sql/history.sql.
INSERT INTO clients BY NAME FROM 'work/clients.parquet';
INSERT INTO securities BY NAME FROM 'work/securities.parquet';
INSERT INTO trades BY NAME FROM 'work/trades.parquet';
INSERT INTO orders BY NAME FROM 'work/orders.parquet';
