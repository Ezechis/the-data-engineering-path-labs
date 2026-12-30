"""A cost that grows by four per cent every day. Who hears of it: the alarm, or the forecast?

    python answers/creeping.py
"""

import sys
from datetime import datetime, timedelta

sys.path.insert(0, ".")
from jump import Hour, rings

BUDGET, BEGIN = 150, datetime(2027, 5, 1)
days = [2 * 1.04**n for n in range(61)]                               # dollars, in May and June
hours = [Hour(BEGIN + timedelta(days=day, hours=hour), dollars / 24) for day, dollars in enumerate(days) for hour in range(24)]
print(f"The first day costs {days[0]:.2f} dollars, and the last one {days[-1]:.2f}. Together {sum(days):,.0f}")
print(f"The alarm for jumps: {len(rings(hours))} calls")
for day in range(6, 61):
    if sum(days[day - 6:day + 1]) / 7 * 30 > BUDGET:
        print(f"The forecast, with a budget of {BUDGET} dollars for 30 days: {BEGIN + timedelta(days=day):%d %B}")
        break
