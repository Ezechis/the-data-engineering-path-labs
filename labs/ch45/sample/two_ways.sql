-- Have it done, or do it ourselves? One hour of Ada costs the firm 6,000 naira.
SELECT way, dollars, hours, format('{:,.0f}', (dollars * 1390 + hours * 6000)::DOUBLE) AS at_1390, format('{:,.0f}', (dollars * 1900 + hours * 6000)::DOUBLE) AS at_1900
FROM 'in/two_ways.csv';
-- At which price of a dollar do the two cost the same?
SELECT more_hours, more_hours * 6000 AS naira_for_them, 75 AS dollars_saved, (more_hours * 6000 / 75)::INTEGER AS same_at
FROM (VALUES (10), (15), (20), (25), (30)) AS guess(more_hours);
