# Lab 1 — Worked answers

Your wording will differ from this. The test is whether somebody following your page would reach the same answers.

## Lab 1: the parcels

One record stands for one parcel the shop accepted for delivery. The list covers the parcels sent out on 16 January 2026. The porter recorded the charges. The rider supplied the delivery times.

| Field | Meaning | Unit or form | What a blank means |
| --- | --- | --- | --- |
| Parcel number (`parcel_no`) | Identifies the parcel | Five digits, kept as text | An error. It is required, and unique in this list. |
| Area (`area`) | Where the parcel is going | Name of an area | An error. Ask the shop for the missing area. |
| Charge (`charge_ngn`) | Amount the shop charged | Naira. Zero is allowed. | An error. Do not assume delivery was free. |
| Delivered at (`delivered_at`) | Time the rider handed over the parcel | Local time on the delivery day | For 00083, the parcel is still on the way. Check with the rider if the box stays empty. |

**Charged altogether:** ₦1,500 + ₦0 + ₦1,500 = ₦3,000.

**Charged for parcels already delivered:** ₦1,500 + ₦0 = ₦1,500. Parcel 00083 is still on the way, so its charge is left out.

**Who to ask about the last box:** the rider, who supplies the delivery times.

The list does not say whether anybody has paid. There is no field for payment.

### Break it on purpose

1. **Lose the zeros.** Compared as text, `81` and `00081` are different, so a program would treat them as two parcels. Adding zeros back until there are five digits works only if you know that every number has five. Ask the shop first.
2. **Fill the blank.** The page now says that all three parcels arrived. The charge for delivered parcels becomes ₦3,000, and nobody has any evidence for the change. A guess in a box looks exactly like a fact.
3. **Repeat a line.** The total rises from ₦3,000 to ₦4,500. The repeated parcel number is the clue, because each parcel has its own. The repeated area is not a clue: two parcels can go to New Haven.

## Extended lab

### 1. Blanks in the trades file

Four of the six `note` fields are blank, which means that no note was written.

Trades T-1004, T-1005 and T-1006 have no `settled_on` date. The dictionary says that they are awaiting settlement, and that you should check whether they are overdue. The three earlier trades each settled two days after the trade date.

### 2. The client file

One record stands for one client of the brokerage. The records are synthetic.

| Field | Meaning | Unit or form | What a blank means |
| --- | --- | --- | --- |
| `client_no` | Identifies the client | Exactly seven digits, kept as text | An error |
| `name` | The person's or company's name | Text | An error |
| `client_type` | What kind of client this is | `individual` or `company` | An error |
| `date_of_birth` | The day a person was born | Calendar date, year first | For an individual, unknown. For a company, not applicable. |
| `risk_profile` | The group the client was placed in | 1 cautious, 2 balanced, 3 adventurous. The codes have an order, so count them, but do not average them. | An error |

Kola Bello is an individual, so his blank means that the date is **unknown**. Harmattan Logistics Ltd is a company, so its blank means that the question is **not applicable**. You need the `client_type` field to tell the two apart.

### 3. The practice rates

One record stands for one currency on one day. The rates are synthetic. A colleague at the practice desk supplied the file, and it was collected on 19 January 2026.

| Field | Meaning | Unit or form | What a blank means |
| --- | --- | --- | --- |
| `rate_date` | The day the rate describes | Calendar date, year first | An error |
| `currency` | The currency being priced | A name spelt the way the source spells it, such as `US DOLLAR` | An error |
| `buying` | The rate at which the bank buys the currency | Naira for one unit of the currency | An error |
| `central` | The rate midway between buying and selling | Naira for one unit of the currency | An error |
| `selling` | The rate at which the bank sells the currency | Naira for one unit of the currency | An error |

The rate of ₦1,548.20 for one US dollar is for **16 January**, although you collected the file on 19 January. If your page has only one date and calls it "Date", nobody can tell which of the two it means.
