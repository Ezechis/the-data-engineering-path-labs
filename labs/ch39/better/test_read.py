from datetime import date
from decimal import Decimal

from commission import Trade
from month import read


def test_every_column_is_where_it_belongs(tmp_path):
    file = tmp_path / "trades.csv"
    file.write_text("trade_id,trade_date,client_no,branch,symbol,side,quantity,price_ngn\n"
                    "T-1,2027-01-29,0004127,Lagos,CHIBANK,BUY,200,78.50\n", encoding="utf-8")
    assert list(read(file)) == [Trade(date(2027, 1, 29), "0004127", "Lagos", Decimal("15700"))]
