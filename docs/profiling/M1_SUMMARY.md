# M1 | Data discovery review

**Recommendation: keep January 2025 as the conditional MVP target.** The
[source review](../../DATA_SOURCES.md) found one monthly catalogue entry,
a successful HTTP HEAD response for a 314.23 MiB CSV and one published
national aggregate. The catalogue lists files. The CSV body was never read.
Local SQL practice can proceed with the archived JSON after owner approval.

Before accepting the historical month, verify the actual header and 19
documented fields, delimiter, encoding, row counts, rejected records and
coverage of all 31 service dates. Check event dates across midnight, repeated
calls, identifier coverage and key collisions across days and operators.
Revisit the delay discrepancy below. Record gaps even when all dates occur.
Full-month loading and performance remain untested.

## Evidence from the archived data

The [manifest](SAMPLE_MANIFEST.md) records the CC0 Infrabel responses, filters,
UTC timestamps and hashes. The [dictionary](DATA_DICTIONARY.md) describes 47
fields across the three original samples.

| Grain | Evidence | Interpretation |
| --- | --- | --- |
| Recorded train call | First 100 daily records, S34-1, Christmas Day 2026. No exact duplicate rows. | One relation on a holiday cannot represent the network or January 2025. |
| Possible journey | Departure date + operator + train number gives 19 groups. Adding the stop name distinguishes all 100 rows. | Neither combination is proven. Adding scheduled arrival or departure time leaves 8 or 6 incomplete keys respectively. |
| Operational point | Original 50 points covered 3 of 16 names. The 14-page snapshot covers 1,359 distinct IDs including those 50. | All 16 names have one exact candidate each, preserving 100 rows. Two spellings of Anderlecht-O each map to two IDs elsewhere. Daily records lack PTCAR_NO. Historical validity and mapping to ptcarid remain open. |
| National month | January 2025: 100 × 105,054 / 115,021 = 91.33462585093157%, matching published regelmaat (91.33% rounded). | Internal arithmetic only. Official domestic measurements cover termini and applicable Brussels junction entries. Do not compare with all sampled stops. |

The [profile](DATA_PROFILE.md) distinguishes explicit nulls from omitted keys
and numeric zeros. Arrival/departure delays respectively include 8/6 nulls,
1/3 zeros and 9/2 negative values. All 94 comparable departures agree with
timestamp differences. On 16 of 92 comparable arrivals, reported delay is
exactly 50 seconds higher. The [investigation](KEY_ANALYSIS.md) identifies
five points, nine train numbers and both directions. The cause is unknown.
Retain the reported value, calculated difference and discrepancy separately.

## Acceptance review

- Source inventory, licenses, access, real samples, provenance, field types,
  missingness, exact duplicates, temporal checks, candidate keys, relationship
  risks and monthly arithmetic are documented. The historical CSV check remains
  conditional as allowed by the sampling plan.
- All three [analysis commands](../../START_HERE.md#reproduce-m1-locally) ran twice
  under Python 3.13.17 and pandas 3.1.2 with byte-identical output per script.
  The profile matched the archived report. All 17 files matched their SHA-256
  hashes before and after the runs. Git ignored all 17 and tracked none.
- Reproduction requires the same local files. A fresh API call may differ.
  Owner review and learning sign-off remain pending. A useful check is to
  explain why 100 observations, 19 groups and 115,021 official measurements
  describe different populations.

## M2 proposal for review

1. Learn images, containers, ports and volumes. Check Windows prerequisites,
   then run one local PostgreSQL container with loopback access, local secrets
   and persistent storage. Verify a restart retains the sample.
2. Load three separate sample tables (100, 1, 1,359 rows). Use the full
   reference without appending the first 50. Preserve original bytes outside
   Git. Record source path, hash and row position for traceability. Keep parsed
   JSONB for key presence checks. Log failed conversions with their source.
3. Consider TEXT for IDs, codes and labels, DATE and TIME for separate local
   events, signed INTEGER seconds, BIGINT counts and NUMERIC percentages.
   Preserve original year/month strings and confirm timezone conventions.
   Distinguish missing keys from explicit nulls before casting. Never impute
   zero or infer cancellation. Avoid unique or mandatory business constraints
   based solely on sample coverage.
4. Practice eight independent SQL checks: row counts by source, exact repeats,
   missing/null/zero counts, signed delay statistics, timestamp gaps, candidate
   grouping collisions, name-match cardinality and monthly arithmetic.
   Use SELECT, WHERE, GROUP BY, HAVING and LEFT JOIN. Group candidate IDs
   per name before joining, retain ambiguous or unmatched rows and compare
   counts before and after. Keep monthly facts separate. Reconcile results
   with M1 and document commands, expected outputs and discrepancies.
