# Lab 2 — The ten sources

A small sample of each source in the chapter's list. Every one is synthetic: invented for this book.

## 1. The branches' CSV list

*How many clients joined?*

```text
client_no,name,branch,opened_on
0061102,Halima Yusuf,Kano,2026-01-08
0061103,Emeka Nwosu,Onitsha,2026-01-12
0061104,Sade Adebayo,Lagos,2026-01-12
0061103,Emeka Nwosu,Onitsha,2026-01-12
```

## 2. The website's applications in JSON

*How many addresses were supplied?*

```json
[
  {"client_no": "0061107", "name": "Bitrus Gyang", "emails": ["bitrus.gyang@example.com"]},
  {"client_no": "0061108", "name": "Funke Ajayi", "emails": ["funke@example.com", "f.ajayi@example.org", "funke@example.com"]},
  {"client_no": "0061109", "name": "Uche Ibe", "emails": ["uche.ibe@example.com", "ibe.u@example.org"]}
]
```

## 3. A photograph of a completed form

*Which client signed it?*

A photograph taken with a phone. A person looking at it can read the client number `0061111` in the box at the top, though the last digit is faint. The signature at the bottom reads "T. Bassey".

## 4. A voice note about two stalls

*Which stalls did the payment cover?*

Somebody listened to it and typed out every word:

> "Good afternoon, Madam Treasurer. I have paid for my stall and my sister's own, the one beside the gate. Please check your phone."

## 5. The trader's daily prices

*What did white garri cost on Tuesday?*

| Date | Item | Unit | Price (₦) |
| --- | --- | --- | --- |
| Monday 12 January 2026 | White garri | Paint bucket | 2,800 |
| Monday 12 January 2026 | Yellow garri | Paint bucket | 3,100 |
| Tuesday 13 January 2026 | White garri | Paint bucket | 2,900 |

## 6. An e-mail with a complaint

*How long after the sale did the buyer complain?*

```text
From: buyer@example.com
To: orders@fabrics.example
Date: Wed, 14 Jan 2026 17:12:00 +0100
Subject: My fabric

Good evening. The fabric I paid for this morning is two yards short.
My transfer was TRF-7741902. Please what can you do?
```

The receipt for that transfer opens Chapter 1.

## 7. Trades in JSON

*How many shares changed hands?*

```json
[
  {"trade_id": "T-2001", "client_no": "0004127", "symbol": "CHIBANK", "quantity": 400},
  {"trade_id": "T-2002", "client_no": "0013350", "symbol": "ALPHACEM", "quantity": 250},
  {"trade_id": "T-2002", "client_no": "0013350", "symbol": "ALPHACEM", "quantity": 250},
  {"trade_id": "T-2003", "client_no": "0020981", "symbol": "BETAOIL", "quantity": 100}
]
```

## 8. A scanned result sheet in a PDF

*Which pupil scored 35 in the second test?*

A person reading the scan would see this:

| Pupil | Subject | First test | Second test |
| --- | --- | --- | --- |
| Chidinma | Basic Science | 32 | 35 |
| Emeka | Basic Science | 35 | 28 |
| Sade | English Language | 27 | 35 |

## 9. A CSV list with dealers' notes

*How many dealers mention a late call?*

```text
trade_id,note
T-3001,Client called late
T-3002,Part of a larger order
T-3003,"Late call, price confirmed"
T-3004,
```

## 10. A receipt beside a typed reference

*Was this transfer reported twice?*

On Monday's sheet, somebody typed the reference `TRF-7741920`. On Tuesday's, somebody typed `TRF-7741902`. The picture of the receipt is attached to both, and a person looking at it reads `TRF-7741902`.
