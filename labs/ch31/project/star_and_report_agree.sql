-- Each trade about which the star and trade_report do not say the same. One row is a trade. No rows is good.
SELECT coalesce(r.trade_id, f.trade_id) AS trade_id, r.branch, b.branch AS branch_in_the_star,
       r.naira, f.naira AS naira_in_the_star
FROM trade_report AS r
FULL JOIN fact_trades AS f ON f.trade_id = r.trade_id
LEFT JOIN dim_branch AS b ON b.branch_key = f.branch_key
WHERE (r.branch, r.naira, r.commission_ngn) IS DISTINCT FROM (b.branch, f.naira, f.commission_ngn)
ORDER BY trade_id;
