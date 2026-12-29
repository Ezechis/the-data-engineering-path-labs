# Before a change is merged

The gate asks first: `bash check.sh`. Nobody looks at a change before it has said yes four times. What it has asked, no person has to ask again.

Whoever made the change reads this page first, and best on the next morning. Then somebody else does.

## Every change

1. Is this what was wanted? Who wanted it, and have they seen what comes out?
2. From when does it count? What about the days before?
3. For whom does it *not* count? Is there an agreement of its own somewhere?
4. Which mistake could this make? Is there a test that would say so, and has anybody seen it red?
5. Where does the expected number in that test come from? Not from the program, please.
6. If it goes wrong tonight, how do we get back? `docs/release.md`
7. Can it be read in a quarter of an hour? If not, make two changes of it.

## A question to the database

1. Is the first line a comment that says which question this answers, and what one row is?
2. Can you say what each `JOIN` does to the number of rows? Can the other table have two for one, or none?
3. After a `LEFT JOIN`, does a condition in `WHERE` throw the blanks away again?
4. Is it grouped by a key, or by a name that two can share?
5. What happens to a blank, in every `<>`, `NOT IN`, `count`, `avg` and `coalesce`?
6. Does a time range end with `<` the next day? Whose clock is it?
7. If there is a `row_number`, does its order leave no ties?
8. Is every number and every name in the text explained? Why is this client left out?
9. Is it in `src/check_answers.py`, with its key and its totals?
10. Has it been tried on rows that are nasty?

## How to say it

Ask, and do not command. Say which remark has to be dealt with, and which is only a thought. Speak of the change, and never of the person.
