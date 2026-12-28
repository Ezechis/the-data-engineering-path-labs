-- Commission by branch
WITH last_note AS (
    SELECT trade_id, max_by(commission_ngn, note_no) AS commission_ngn
    FROM contract_notes
    GROUP BY trade_id
)
SELECT coalesce(b.branch, 'The app') AS branch, sum(n.commission_ngn) AS commission
FROM trades AS t
LEFT JOIN last_note AS n ON n.trade_id = t.trade_id
LEFT JOIN trade_branch AS h ON h.trade_id = t.trade_id
LEFT JOIN branches AS b ON b.branch_code = h.branch_code
GROUP BY b.branch
ORDER BY commission DESC;
