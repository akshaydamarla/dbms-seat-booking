# DBMS Lab · Two students, one seat

Both clients want seat A1 for the morning session. One sees an empty table and still cannot book it. Run this lab to distinguish lock contention from a uniqueness violation.

```sh
python3 booking.py
python3 -m unittest -v
```

Requires Python 3.11+ with SQLite. Both connections use the same temporary database file. The program removes it on exit.

| Step | Connection A | Connection B |
| --- | --- | --- |
| 1 | Starts an immediate transaction and inserts A1 | Reads zero committed rows |
| 2 | Holds the write lock | Gets SQLITE_BUSY even if requesting A2 |
| 3 | Commits A1 | Starts a group booking for A2 and A1 |
| 4 | Keeps A1 | Hits the primary key on A1 and rolls back A2 |

The primary key pairs the session with the seat. A second uniqueness constraint allows a student only one seat per session. Foreign keys reject seats outside the seed list.

## Try the alternate outcome

Change the first connection's commit to a rollback in the demo. Both rows from the second connection should then survive. The first attempt still fails because the other writer is active at that point.

The experiment deliberately interleaves operations with a zero-second lock timeout. It demonstrates SQLite's single-writer behavior without sleeps or nondeterministic thread scheduling.
