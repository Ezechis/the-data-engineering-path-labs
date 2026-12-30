-- What would it cost to leave, if everything is inside the product, and if our files are outside?
SELECT what, how_many, hours_from_the_inside AS inside, hours_with_our_files AS our_files FROM 'in/leaving.csv';
SELECT sum(hours_from_the_inside) AS hours_inside, sum(hours_with_our_files) AS hours_our_files,
       format('{:,.0f}', sum(hours_from_the_inside) * 6000.0) AS naira_inside, format('{:,.0f}', sum(hours_with_our_files) * 6000.0) AS naira_our_files,
       format('{:,.0f}', ((140 - 100) * 0.09 * 1390)::DOUBLE) AS naira_for_the_door
FROM 'in/leaving.csv';
