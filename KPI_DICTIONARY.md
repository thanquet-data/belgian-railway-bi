# KPI dictionary — draft for validation

## M4-D operational contracts for owner review

See [eligibility and sensitivity](docs/profiling/DELAY_SENSITIVITY.md).
For either side, measurable means both timestamps exist. Eligible adds a
reported delay. “Measured” in the table below means eligible. Use published
seconds as the proposed primary series and elapsed seconds for QA on the
same eligible events. Keep arrival and departure denominators separate.
Classify each series independently as early (<0), exact (0), slight (1–359),
significant (360–899), major (>=900) or unknown (NULL). These are project bands.

See the [read-only audit](docs/profiling/M4A_ANALYTICAL_AUDIT.md). These
definitions refine the M1 proposals. Count each call once within the service
date, operator, point and relation filter context. Include all operators and
point types by default. Label this scope explicitly. A measured arrival
requires a reported delay and both complete actual and planned arrival
timestamps. Keep signed seconds, zero and source mismatches. Exclude unknown
inputs only from the relevant ratio. Return blank on zero denominator.

| Metric | Numerator / denominator | January 2025 baseline |
| --- | --- | --- |
| Observed arrival share under six minutes | 100 × measured arrivals with reported delay <360 s / measured arrivals | 1,712,336 / 1,869,060 = 91.61% |
| Major observed delay share | 100 × measured arrivals with reported delay >=900 s / measured arrivals | 42,052 / 1,869,060 = 2.25%, project threshold |
| Mean positive reported delay | Sum of positive measured arrival seconds / positive measured arrivals / 60 | 242,779,080 / 1,350,016 / 60 = 3.00 min rounded |
| Measured arrival coverage | 100 × measured arrivals / all call records | 1,869,060 / 1,965,004 = 95.12%. Includes likely non-applicable events in the denominator, no missing-service inference |
| Reported vs elapsed discrepancy share | 100 × unequal signed seconds / measured arrivals | 414,179 / 1,869,060. Investigate before choosing any alternative measure |
| National monthly punctuality | Display original non-neutralized regelmaat. Check 100 × reg / tel within published month | 105,054 / 115,021 rounds to 91.33% |

Four published arrival delays lack complete clocks. Flag them separately.
One long service can generate many observations. These rates are call-weighted,
not passenger or journey weighted. Do not compute a gap against the national
rate. Never average rates across months without compatible denominators.
Keep cancellations, journey counts and paired changes disabled until
eligibility, sequence and denominators are supported independently.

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
