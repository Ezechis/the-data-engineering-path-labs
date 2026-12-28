# Before a question is merged

Whoever wrote it reads this list first. Then somebody else does.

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
