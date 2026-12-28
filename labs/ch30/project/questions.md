# The questions that people ask, decided

Before a report is made, its question gets a sheet here. Whoever asks reads it first.

## Which branch did better this year, and with which clients?

- **Asked by:** the head of trading, on 28 December 2026. For the meeting on Wednesday.
- **What happened:** a trade was done. Orders that led to nothing do not count.
- **One row is:** one trade.
- **Key:** trade_id
- **Branch means:** the branch that handled the trade, and not the town in which the client lives. Trades from the app belong to no branch. They are shown, and they are not ranked.
- **Better means:** we earned more commission. In naira, by the last note that we sent for each trade.
- **This year means:** the day of the trade, from 1 January to 23 December 2026.
- **Clients means:** client numbers. Two of our clients have the same name.
- **Left out, and said so:** trades whose note has not been sent yet.
- **The report:** the view `trade_report` has one row for each trade. `reports/commission_by_branch.sql` adds it up.
- **Whose words:** "branch" is the back office's word for who handled the trade. For *opening an account*, the head of sales has another rule: the branch that completed the opening. The two are not the same, and both are right.
