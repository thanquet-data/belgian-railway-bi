# M2-E | SQL fundamentals

Use the three lab tables in railway_bi. The daily sample covers 100 stop
observations on one holiday. Keep sample findings separate from published
monthly measures.

## Learning path

| Exercises | Skills | Railway application |
| --- | --- | --- |
| 01–02 | SELECT, FROM, LIMIT | Preview train calls and reference points |
| 03–04 | Column selection, AS | Label train and monthly fields |
| 05–06 | WHERE, comparisons | Filter signed delays |
| 07–09 | AND, OR, IN, BETWEEN | Combine stop and delay criteria |
| 10–11 | ORDER BY, DISTINCT | Sort events and identify distinct labels |
| 12–13 | IS NULL, IS NOT NULL | Separate missing and recorded times |
| 14–15 | COUNT, MIN, MAX, AVG, SUM | Describe observed delays in seconds |
| 16 | CASE WHEN | Classify observations while preserving unknowns |

## Learning log

The owner reported external SQL practice and professional experience. The
remaining local exercises were waived at M2 closeout. No local solutions
were signed off. The [SQL worksheet](../../sql/lab/01_sql_fundamentals.sql)
is preserved as received.

Exercise 01 attempt, reproduced from the learner's submission:

```sql
SELECT *
FROM lab.train_stop_observations
LIMIT 10;
```

The learner reported ten rows. The query correctly limited the result but
selected stop observations. The exercise requested operational points.
The correction and later tasks were waived. The original syllabus above
is retained for reference.
