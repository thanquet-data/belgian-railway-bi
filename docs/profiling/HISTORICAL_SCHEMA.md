# January 2025 | M3-D source contract review

## Run ledger (2026-12-26 UTC)

Two [CLI commands](../setup/INGESTION_CLI.md) produced three immutable archives.
Each request succeeded on its first attempt. The pipeline counted 1,049,028
response body bytes against 11,534,336 allowed. Headers and TLS overhead are
outside these counters. Local manifests live under data/ingestion/manifests/
with the run ID as filename and .json extension.

| Source | Run ID | UTC start | HTTP | Body bytes | Limit | Validation |
| --- | --- | --- | --- | ---: | ---: | --- |
| National | 23d540372caf4d179d8a994cfed6c5eb | 22:37:23 | 200 | 289 | 5 MiB | checked |
| Catalogue | afa2e1d775c247cbb03cbccac44e1bab | 22:37:54 | 200 | 163 | 5 MiB | checked |
| CSV | d3b426b86d764961955e61250b564e0b | 22:37:54 | 206 | 1,048,576 | 1 MiB | partial |

The [catalogue](../../DATA_SOURCES.md) returned a single January file link.
Content-Range was `bytes 0-1048575/329488802`. The CSV manifest links to
the catalogue run. Each validation checks the acquisition plan fingerprint,
path, transfer metadata, size and SHA-256. Reports are separate from manifests.

National JSON matches M1 byte for byte, including all 11 fields of the only
row. The published regelmaat value is 91.33462585093157. The ratio
105054 / 115021 multiplied by 100 also rounds to 91.33%. The prefix cannot
reproduce the national measure.

## Historical CSV contract v1 (prefix evidence only)

The initial 19-column check blocked the file. The actual header is

```csv
DATDEP,TRAIN_NO,RELATION,TRAIN_SERV,PTCAR_NO,THOP1_COD,LINE_NO_DEP,REAL_TIME_ARR,REAL_TIME_DEP,PLANNED_TIME_ARR,PLANNED_TIME_DEP,DELAY_ARR,DELAY_DEP,CIRC_TYP,RELATION_DIRECTION,PTCAR_LG_NM_NL,LINE_NO_ARR,PLANNED_DATE_ARR,PLANNED_DATE_DEP,REAL_DATE_ARR,REAL_DATE_DEP
```

Header SHA-256 including LF is
`a9685c93af9726d642124ea8c9b99c6485ec65e76942b9adcb2aec5a6f3f1a43`.
The [reader](../../ingestion/readers.py) requires exactly these unique
names and maps by name. Order is reported. The whole prefix contains ASCII
bytes only, no BOM, comma separators, LF endings and no double quotes.
UTF-8 decoding works here. Non-ASCII encoding and producer escaping rules
remain open. Double-quoted multiline fields are covered by synthetic tests.

- DATDEP uses DDMMMYYYY. All 6,091 complete rows have 01JAN2025. Actual
  and planned event dates also include 02JAN2025. Compare complete event
  timestamps to handle midnight. Other month abbreviations remain provisional.
- Clocks use H:MM:SS or HH:MM:SS. Requiring two hour digits initially
  rejected 1,079 rows. Only the comparison copy is padded and converted.
- Empty fields remain distinct from zero. Arrival date, time, line and delay
  fields each have 263 blanks, departure equivalents 260. Arrival and departure
  delays contain 64 and 121 zeros respectively. Preserve signed seconds.
- THOP1_COD has 2,972 equals signs, 1,813 D, 741 P, 543 empty, 11 V and
  11 C values. CIRC_TYP is always 1 here. Preserve both as text. Their
  business definitions have not been verified.
- Keep train, line and point identifiers as text. Preserve original bytes.
  One final fragment ends inside a time value. It is excluded from counts
  and rejects. A truncated multibyte character or open quoted record at the
  prefix boundary is handled separately from full-file syntax errors.

## Cross-source checks and limits

The [M1 daily sample](DATA_DICTIONARY.md) has 18 lowercase JSON fields,
ISO dates and JSON nulls. Its names correspond to the CSV after case
conversion except for three historical-only fields, PTCAR_NO, THOP1_COD
and CIRC_TYP. Daily service date 2026-12-25 and prefix date 2025-01-01
are holidays. Neither sample represents the month or the network.

PTCAR_NO contains one to four digits here, no blanks. Exact text comparison
against 1,359 unique ptcarid values from 14 M1 pages captured 2026-12-26
matched 288/288 distinct IDs and 6,091/6,091 rows. PTCAR_LG_NM_NL also
matched longnamedutch on every matched row. No preview rows, fuzzy matches
or numeric conversions were used. This is a candidate relationship only.
Check uniqueness, unmatched rows, historical validity and row counts again
before enrichment. No foreign key follows from this sample.

All 6,091 complete observations passed structure and period checks.
Reported delay minus elapsed seconds between planned and actual timestamps
gave these non-blocking findings.

| Event | Negative delays | Nonzero differences | +1 s | +50 s | +51 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Arrival | 2,119 | 1,589 | 1,252 | 280 | 39 |
| Departure | 1,269 | 519 | 501 | 0 | 0 |

Other differences on each side were +38 (11), +64 (5), +4 (1) and +71 (1)
seconds. M1 daily data had 16 arrival differences of +50 seconds. No cause
or correction is inferred. Preserve reported values for later investigation.

The [validator](../../ingestion/validate.py) returns partial and
complete_batch=false. Check all 31 service dates, encoding, marker values,
row widths and schema drift on a separately approved full file. Even seeing
all dates would not prove every expected train call was published.
