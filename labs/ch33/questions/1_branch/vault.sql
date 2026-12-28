WITH last_note AS (
    SELECT trade_id, max_by(commission_ngn, note_no) AS commission_ngn
    FROM sat_note
    GROUP BY trade_id
),
newest_branch AS (
    SELECT branch_code, max_by(branch, true_from) AS branch
    FROM sat_branch
    GROUP BY branch_code
)
SELECT coalesce(b.branch, 'The app') AS branch, sum(n.commission_ngn) AS commission
FROM link_trade AS l
LEFT JOIN last_note AS n ON n.trade_id = l.trade_id
LEFT JOIN newest_branch AS b ON b.branch_code = l.branch_code
GROUP BY b.branch
ORDER BY commission DESC;
