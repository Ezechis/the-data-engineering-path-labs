# What is in the database, and why

One line for each table and each view. If you add one, add its line here. `tests/test_design_page.py` will remind you.

## Tables

| Table | One row is | Key | Why it is a table of its own |
| --- | --- | --- | --- |
| `clients` | a client of the brokerage | `client_no`, seven digits, made up by us | Name, city and risk profile are facts about a person, and not about a trade |
| `securities` | a company whose shares can be traded | `symbol`, given by the exchange | The company's name is written once |
| `trades` | a trade that was done | `trade_id` | It points at one client and one company |
| `branches` | a branch that handles trades | `branch_code`, three letters | The branch's name is written once |
| `trade_branch` | a trade that a branch handled | `trade_id` | The back office tells us, and not the list of trades. A trade from the app is not here |
| `contract_notes` | a note that was sent to a client | `note_no` | A trade can have two, if the first one was wrong. The last one counts |
| `orders` | something a client asked for | `order_id` | An order may never become a trade |
| `fx_rate` | one currency on one day of 2026 | `rate_date` and `currency` together | The reports join it, so a day must not be there twice |
| `published` | one line of the Central Bank's list, as it came | `id`, given by the bank | We do not correct somebody else's list. We keep it, and decide in a view |
| `currency_name` | one name that the bank has given up | `published_as` | A decision by a person, written down as data |
| `inflation` | one figure: a basket, in a month, compared in one way | `month`, `basket` and `compared_with` together | The bank has eight figures in one record. Here they are eight rows, so one question can go over all of them |
| `inflation_series` | one heading of the bank's list | `published_as` | What a heading means is a decision by a person |
| `prices` | one share on one day | `day` and `symbol` together | It has shares that our clients do not trade, so it does not point at `securities`. If nobody traded a share, `close` is blank and `volume` is 0 |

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
