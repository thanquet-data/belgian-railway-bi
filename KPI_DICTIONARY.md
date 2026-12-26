# KPI dictionary — draft for validation

## M1 evidence and scope

The [January 2025 national record](docs/profiling/KEY_ANALYSIS.md) passes an internal check:
`100 × reg / tel = 100 × 105054 / 115021 = 91.33%` rounded to two decimals,
matching unneutralized `regelmaat`. Count measurements at domestic termini and
applicable Brussels junction entries. Keep neutralized and year-to-date fields separate.

Operational formulas remain provisional. Preserve signed delays and flag the
16 unexplained +50 second arrival differences. Exclude unknown delays and
report a rate as unavailable when its denominator is zero. Do not count
candidate train groups as validated journeys. M2-D checked sample load integrity
in SQL. Independent KPI reconciliation remains scheduled for M5.

| KPI | Proposed calculation / scope | Grain / caveat |
| --- | --- | --- |
| Official punctuality (%) | Use published non-neutralized national metric, clearly label source | Month; not all observed stops; do not average monthly percentages without denominators |
| Observed arrival punctuality (%) | Eligible measured arrivals with delay < 360 s / eligible measured arrivals × 100 | Stop observation; not official punctuality; exclude missing arrival delay, retain valid early arrivals |
| Mean positive arrival delay (min) | Mean of positive valid arrival delays / 60 | Stop observation, denominator is delayed arrivals with delay > 0 |
| Number of reconstructed journeys | Count distinct validated circulation key | Train number alone insufficient; validate date/operator and sequence |
| Major observed delay rate (%) | Eligible measured arrivals with delay >= 900 s / eligible measured arrivals × 100 | Proposed analytic threshold, not official |
| Cancellation rate (%) | Use published numerator, denominator and categories per source methodology; reconcile before aggregate | Month/operator; no station slicing without finer data |
| Change in delay (min) | Difference in observed arrival delay between comparable ordered stops / 60 | Requires validated ordering and pairing; not a cause attribution |
| Month-over-month change (pp) | Current percentage minus comparable prior month percentage | Same scope, denominator rules and completed periods |
| Monthly causes of lost punctuality | Published attribution fields, per official scoring methodology | Month/category; not incident counts or individual causes |

Documentation for each published KPI: business owner persona, source/version, filters, numerator/denominator, units, grain, SQL validation query, DAX measure, exclusions, known limitations.

Test boundary: 359 s punctual and 360 s late under the proposed operational stop metric; negative valid delay remains punctual; NULL is unknown, not punctual or zero.
