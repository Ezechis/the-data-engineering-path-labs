"""Is each trade in the report once, and only once? A total cannot tell you that."""

import duckdb


def wrong_trades(database: duckdb.DuckDBPyConnection, report: str) -> list[tuple[str, str]]:
    """Return each trade that the report has lost, does not know from our list, or shows more than once."""
    return database.execute(f"""
        WITH report AS ({report})
        SELECT 'missing' AS what, trade_id FROM (SELECT trade_id FROM trades EXCEPT SELECT trade_id FROM report)
        UNION ALL
        SELECT 'not ours', trade_id FROM (SELECT trade_id FROM report EXCEPT SELECT trade_id FROM trades)
        UNION ALL
        SELECT 'more than once', trade_id FROM report GROUP BY trade_id HAVING count(*) > 1
        ORDER BY what, trade_id""").fetchall()


if __name__ == "__main__":
    brokerage = duckdb.connect("brokerage.duckdb", read_only=True)
    for name, join in [
        ("beside the rates", "LEFT JOIN fx_rate AS r ON r.rate_date = t.trade_date AND r.currency = 'US DOLLAR'"),
        ("beside the addresses", "JOIN client_emails AS e ON e.client_no = t.client_no"),
    ]:
        found = wrong_trades(brokerage, f"SELECT t.trade_id FROM trades AS t {join}")
        print(f"{name}: {len(found)} trades are wrong")
        for what, trade in found:
            print(f"    {trade} {what}")
