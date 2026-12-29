# What is in the database, and why

One line for each table and each view. If you add one, add its line here. `tests/test_design_page.py` will remind you.

## Tables

| Table | One row is | Key | Why it is a table of its own |
| --- | --- | --- | --- |
| `clients` | a client of the brokerage | `client_no`, seven digits, made up by us | Name, city and risk profile are facts about a person, and not about a trade |
| `securities` | a company whose shares can be traded | `symbol`, given by the exchange | The company's name is written once |
| `trades` | a trade that was done | `trade_id` | It points at one client and one company. `src/play.py` makes it from what the office has answered |
| `answers_in` | an answer of the office that is in this database | `file`, its place in `raw/` | `src/night.py` takes in only what is not here |
| `branches` | a branch that handles trades | `branch_code`, three letters | The branch's name is written once |
| `trade_branch` | a trade that a branch handled | `trade_id` | It comes with the trade. A trade from the app is not here |
| `contract_notes` | a note that was sent to a client | `note_no` | A trade can have two, if the first one was wrong. The last one counts |
| `opening_holdings` | a client and a share, at the end of 2025 | `client_no` and `symbol` together | Without it, nobody could know what a client holds |
| `month_ends` | a share on the last trading day of a month | `day` and `symbol` together | `prices` knows January only. These come from the back office |
| `public_holidays` | a public holiday | `day` | The government decides, and it can decide late. So it is a list, and not a rule |
| `slips` | something that a client told the front desk | `slip_no` | A list says what is true on its day. A slip says since when |
| `orders` | something a client asked for | `order_id` | An order may never become a trade |
| `fx_rate` | one currency on one day of 2026 | `rate_date` and `currency` together | The reports join it, so a day must not be there twice |
| `published` | one line of the Central Bank's list, as it came | `id`, given by the bank | We do not correct somebody else's list. We keep it, and decide in a view |
| `currency_name` | one name that the bank has given up | `published_as` | A decision by a person, written down as data |
| `inflation` | one figure: a basket, in a month, compared in one way | `month`, `basket` and `compared_with` together | The bank has eight figures in one record. Here they are eight rows, so one question can go over all of them |
| `inflation_series` | one heading of the bank's list | `published_as` | What a heading means is a decision by a person |
| `prices` | one share on one day | `day` and `symbol` together | It has shares that our clients do not trade, so it does not point at `securities`. If nobody traded a share, `close` is blank and `volume` is 0 |

## The star

These tables are for asking. dbt makes them from the others, with the files in `models/`. `models/about.yml` says what one row is, what is never blank, where each key points and what must add up, and a table that breaks its word stops the build. Nobody changes a row in them by hand: the next build would take it back.

| Table | One row is | Key | What it decides |
| --- | --- | --- | --- |
| `dim_day` | a day, whether we traded or not, from 1 January 2026 to the end of the month of the last trade | `day` | Which days were trading days |
| `client_history` | a client, for a stretch of time | `client_no` and `valid_from` together | `src/client_history.py` makes it, from every list and the slips. A new city or risk profile gets a new line. A name is written over |
| `dim_client` | a client, for a stretch of time | `client_key`, our own | The same lines. `is_newest` marks the last one of each client |
| `dim_security` | a company | `security_key`, our own | A sector that nobody has told us is `Not known` |
| `dim_branch` | a branch, and a row for the app | `branch_key`, our own | The app is no branch, and it has a row, so that no trade gets lost |
| `fact_trades` | a trade | `trade_id` | It points at the client **as they were on that day**. The commission is that of the last note. Everything in it may be added up |
| `wide_trades` | a trade, with all its words | `trade_id` | Nothing. It is the star, put together once. It knows only what was traded: a client who never traded is not in it |
| `fact_holdings` | a client, a share and the end of a month | `day`, `client_key` and `security_key` together | It is a level. Add it up over clients and shares, and **never over months** |

## Views

| View | One row is | What it decides |
| --- | --- | --- |
| `orders_lagos` | an order | The day and the month are those of the clock in Lagos |
| `rate_once` | one currency on one day | Names are tidied. If two rates of a day disagree, neither is used |
| `trades_in_dollars` | a trade | The rate is the central rate of the same day. If there is none, the dollars are blank |
| `trade_report` | a trade | What "branch" and "commission" mean, as `docs/questions.md` says: the branch that handled the trade, and the last note |
| `days_in_dollars` | a day with at least one trade | It says how many trades had no rate |

## What is not stored

- **The amount of a trade.** It is `quantity * price_ngn`. Two numbers that must agree will one day disagree.
- **How many trades a client has.** Count them.

## What looks like a copy, and is not

- **`price_ngn` in `trades`.** It is the price of that trade. The closing price of the day, in `prices`, is another fact.
