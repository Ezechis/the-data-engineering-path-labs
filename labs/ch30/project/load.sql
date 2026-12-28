-- Fill the project's tables. Clients and companies first, because the others point at them.
-- The rates come from sql/history.sql.
INSERT INTO clients BY NAME FROM 'work/clients.parquet';
INSERT INTO securities BY NAME FROM 'work/securities.parquet';
INSERT INTO trades BY NAME FROM 'work/trades.parquet';
INSERT INTO orders BY NAME FROM 'work/orders.parquet';
INSERT INTO branches BY NAME FROM 'work/branches.parquet';
INSERT INTO trade_branch BY NAME FROM 'work/trade_branch.parquet';
INSERT INTO contract_notes BY NAME FROM 'work/contract_notes.parquet';
