# Operational Performance | M5-E

Refresh for English weekdays and the calculated Arrival category. Use the
three slicers together. Click one matrix value to populate Time Slot Details.
Clear all filters for the [SQL checks](checks/operations.sql).

## January and February 2025

All 3,313,810 eligible arrivals had a planned hour. Planned and actual dates
differed from service date on 15,876 and 16,979 calls respectively. They
differed from each other on 1,705 calls. Monday 00 means scheduled hour
00 for Monday service, potentially on Tuesday. No date correction.
Check Thursday 02 (14 eligible, 21.43%) and Monday 00 (2,036, 6.04%).
Below 100 calls one event moves the rate by more than one percentage
point, so grey overrides the descriptive 2% and 4% colour thresholds.
No eligible events means blank. A measured zero should display 0.00%.

Rank the 111 published relation labels by share of eligible arrivals at
least 900 seconds late. Combine operators and directions within selection.
These groups can cover multiple services. Require 1,000 eligible arrivals
after filtering so one threshold change moves the rate by at most 0.1
percentage point. This does not guarantee independent observations.
Break cutoff ties by higher volume then label. Fewer than ten results is valid.
Expect EURST (43,688 eligible, 20.39%), TGV (256 / 1,572, 16.28%) and ICE
(15,960, 12.3684%) first. IC 18 ranks tenth (75,610, 3.9836%).

Arrival Category Share removes only the ordered display category filter.
Across 3,487,225 calls expect early 870,776, exact 32,973, slight 2,104,250,
significant 221,398, major 84,422 and missing 173,406. Shares total 100%
before rounding. Nine exact reports lack complete clocks. The major band
uses all calls while the major rate KPI uses eligible arrivals only.
February 3 had the lowest daily arrival punctuality (78.469%, departures
78.994%). No inference about cancellations or causes.

## Acceptance

SQL aggregates, TMDL deserialization, field references and rectangle bounds
checked locally. Verify compilation, matrix colour rules, click behaviour,
absence of a blank hour, table widths, English weekday order, category sums
and top ten in Desktop. Filter to EURST then one direction and confirm that
the ranking threshold is reapplied. Check month changes and reset filters.
No national fact is used.

## Final Desktop check

Desktop kept showing a standard tooltip. The unused hidden page and its
binding were removed. Four cards now form a persistent panel. Single Arrival
Cell requires one direct filter on each matrix axis. A narrow slicer context
alone should never activate it. The cards reuse the existing eligible count,
major count and rate. No calculation changes to the operational KPI.

1. With no selection expect a prompt. Click Thursday 02:00. Expect 14
   eligible arrivals, 3 major delays, 21.43% and Low sample size.
2. Click Monday 00:00. Expect 2,036 eligible arrivals, 123 major delays,
   6.04% and no low sample warning. Midnight is a valid hour.
3. Ctrl-click a second cell or clear the selection. Expect the prompt.
4. Repeat with month, relation and direction filters. Compare the selected
   matrix value and panel. Clicking must leave KPIs and lower charts unchanged.
5. If needed, select the matrix and use Format > Edit interactions. Choose
   Filter for all four detail cards and None for all other data visuals.

Static checks passed for the two-page report, 17 operational visuals and
68 interaction entries. The owner confirmed the panel in Desktop and the
corrected Midnight scenario during [M5-G](VALIDATION.md).

No observations have a planned arrival hour of 03 in this release. Hours
02 and 04 have 17 and 10,063 calls respectively. No hour is excluded by design.
The hidden Arrival band order maintains category order. The denominator
clears both category and sort key. Check shares sum to 100% before rounding.
Round TGV directly from 16.284987277... to avoid double rounding.
