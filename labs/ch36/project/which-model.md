# Which model we chose, and why

Written on 28 December 2026. Read it again when one of the five answers changes.

| Question | Our answer |
| --- | --- |
| Who asks? | Three people at the brokerage, in SQL. The branches get a file |
| What do they ask? | How much, by day, branch, client, company and sector. Next month they will ask something that nobody has thought of |
| How many places does the data come from? | Two: our own books, and the Central Bank. The smaller firm would be a third |
| How often do the sources change their form? | Twice in the last year |
| Who looks after it? | One person, who also does other things |

**So: a star, made from tables in normal form.**

1. **As it came:** `raw/`, every file, never changed.
2. **Put together:** the tables in `sql/`, in normal form. One fact in one place. They refuse what cannot be.
3. **Ready to ask:** the star in `models/`, and one wide table that is made from it.

**What we did not choose**

- **Only a wide table.** It cannot say how many clients we have, because a client who has never traded is in no line of it. A sector that becomes known would have to be changed in 57 places. So it is made *from* the star, and never the other way round.
- **A vault.** It keeps everything that every source has ever said, and it is good at that. We have two sources, and `raw/` keeps what they said. If the smaller firm's books come in, and a third firm's after them, we look at it again.

**What would change our mind:** a third firm, or somebody in an office who must prove what we knew on which day.
