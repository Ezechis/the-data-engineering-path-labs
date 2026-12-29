-- What the office answers at one moment. commands.sh shows which moment belongs to which step.
-- Step 1: Wednesday at five. Our newest stamp is that of Tuesday evening
SELECT count(*) AS rows, count(*) FILTER (trade_id = 'T-1318') AS has_1318, count(*) FILTER (trade_id = 'T-1319') AS has_1319
FROM trades WHERE changed_at > '2027-01-05 16:59:05';
-- Step 2: Wednesday at five
SELECT trade_id, trade_date, changed_at FROM trades WHERE trade_id IN ('T-1318', 'T-1319') ORDER BY trade_id;
-- Step 3: Thursday at five. Our newest stamp is that of Wednesday evening
SELECT trade_id, changed_at FROM trades WHERE changed_at >= '2027-01-06 16:59:48' ORDER BY changed_at, trade_id LIMIT 3;
-- Step 4: Thursday, 14:31. The second page
SELECT trade_id, symbol, quantity FROM trades
WHERE trade_date >= '2027-01-04' ORDER BY trade_id LIMIT 6 OFFSET 6;
-- Step 5: Thursday, 14:32. The third page
SELECT trade_id, symbol, quantity FROM trades
WHERE trade_date >= '2027-01-04' ORDER BY trade_id LIMIT 6 OFFSET 12;
-- Step 6: Thursday, 14:32. The third page, asked in another way
SELECT trade_id, symbol, quantity FROM trades
WHERE trade_id > 'T-1313' ORDER BY trade_id LIMIT 6;
