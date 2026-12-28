# Who are our ten best clients?

- **Asked by:** Emeka. He wants to write to them before the New Year.
- **What happened:** a trade was done, and the firm earned commission on it.
- **One row is:** one client.
- **Key:** client_no
- **Left out, and said so:** trades whose note has not been sent yet.

```sql
SELECT client_no, client, sum(commission_ngn) AS commission
FROM trade_report
GROUP BY client_no, client
ORDER BY commission DESC
LIMIT 10;
```
