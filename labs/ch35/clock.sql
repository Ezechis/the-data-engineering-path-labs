-- Step 1: Half past midnight in Lagos, on a computer that keeps London's winter hour
SELECT TIMESTAMP '2027-01-15 00:30' AS in_lagos,
       in_lagos - INTERVAL 1 HOUR AS on_the_computer,
       CAST(in_lagos AS DATE) - 1 AS yesterday_in_lagos,
       CAST(on_the_computer AS DATE) - 1 AS yesterday_on_the_computer;
