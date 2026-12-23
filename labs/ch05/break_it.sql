-- Lab 5: the chapter's three break-it experiments.

-- Experiment 1: put the same trade in twice
INSERT INTO trades VALUES
('T-1001','2026-01-12','0004127','DELTAFOODS','BUY',20000,12.40);

-- Experiment 2: forget one comma
SELECT trade_id quantity FROM trades ORDER BY trade_id LIMIT 2;

-- Experiment 3: misspell FROM
SELECT trade_id FORM trades;
