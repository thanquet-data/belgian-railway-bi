# Monthly extension | February 2025 preflight

The preflight below records Mission 026. [Mission 027](../profiling/2025_02_HISTORICAL_PROFILE.md)
completed acquisition, validation, inactive loading and isolated rehearsal.
Do not repeat acquisition. [Mission 028](JAN_FEB_RELEASE.md) completed the
one-time migration and publication. January and February are active.
The historical procedure below records the earlier gates.

## Availability and budget

On 2026-12-27 around 17:14 UTC the Infrabel
[catalogue](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/stiptheid-gegevens-maandelijksebestanden/records?where=mois%3Ddate%272025-02-01%27&limit=1)
returned one match (HTTP 200, 163 bytes). HEAD on the linked
[CSV](https://fr.ftp.opendatasoft.com/infrabel/PunctualityHistory/Data_raw_punctuality_202502.csv)
returned 200 and 254,626,998 bytes (242.83 MiB), Last-Modified 2025-03-05
06:00:42 GMT. The national endpoint returned one matching month with
select=maand (53 bytes). HEAD on the [unprojected query](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/nationale-stiptheid-per-maand/records?where=maand%3Ddate%272025-02-01%27&limit=1)
returned 200 and 285 bytes. No HTTP Range capability, schema, counts of
historical calls or national values were inferred from these headers.

| Future operation | Cumulative body cap per invocation |
|---|---:|
| Catalogue for prefix | 5 MiB |
| CSV prefix via HTTP 206 | 1 MiB |
| National JSON | 5 MiB |
| Catalogue for full | 5 MiB |
| Full CSV including retries | 500 MiB |
| Total for one sequence | 516 MiB |

Two CSV bodies of the announced size fit in 500 MiB. This permits a restart
after a late interruption. Limits are per command including retries. No global
counter spans manual reruns. Stop and review the remaining budget before
restarting. Header bytes are excluded. Check available resources again at run time.

Windows C free 634.25 GiB, available physical RAM 6.80 GiB. Docker memory
capacity 15.16 GiB. Database filesystem and /tmp showed 951.10 GiB available
on the same virtual backing store. These figures are not additive. The host
limits actual growth. PostgreSQL was healthy. Allow headroom for WAL, temporary
COPY, sorts and simultaneous old and rebuilt marts.

## Execution after explicit approval only

1. Recheck HEAD and catalogue. Use the existing CLI with --month 2025-02.
   Run historical fetch with --prefix-only --max-mib 1 and national fetch
   with --max-mib 5. Stop on ignored Range, size drift or ambiguous catalogue.
   Validate the catalogue manifest, CSV prefix and national manifest. Save
   each successful validate stdout as UTF-8 JSON under data/ingestion/reports
   using its manifest filename, without overwriting prior evidence.
2. Check 206, exact Content-Range and total size, SHA-256, first complete
   records, the 21-column contract and text identifiers. Review national
   counts, rate, year, reporting month and YTD. Enter the verified prefix
   digest alongside size in config/months.toml. Enable full only with
   explicit authorization. A size or prefix change requires a new reviewed
   versions entry. Retain the old entries and January legacy plan hash.
   Source metadata stays in sources.toml. Operational authorization is
   separate. A plan alone cannot enable a full transfer.
3. Use historical fetch with --full --max-mib 500 once authorized. Validate
   the second catalogue and the full manifest. Confirm identical first MiB,
   exact size, entire SHA-256, 28 service days and zero rejects. Preserve
   overnight events into March. A changed schema or missing day blocks release.
   Equal size and prefix do not prove full-file identity. Use the full hash.
4. Only after load approval, enable load for this period. Use load --target main
   --manifest for both checked manifests, never --publish. Replay for idempotence.
   Run python -m ingestion.reconcile_month --month 2025-02 --candidates
   HISTORICAL_UUID NATIONAL_UUID using the ingestion environment. Check
   original hashes, daily distributions, codes, missing fields, anomaly counts,
   geographical coverage and national payload. Record the two fingerprints,
   row counts, manifest hashes and UUIDs for independent owner review.
5. Freeze writers and BI refresh. After separate publication approval use the
   owner in railway_bi inside a single explicit transaction. Run
   [003](../../sql/raw/003_monthly_approvals.sql) once to register the original
   versions before replacing the initial UUID check with an approved-version FK.
   The full-only composite FK remains. Keep the ingestion role unable to
   write pointers. Prepare the following session-local table and insert
   exactly two independently reviewed rows. Never select latest automatically.

~~~sql
CREATE TEMP TABLE release_request (
    source text PRIMARY KEY, period text NOT NULL, id uuid NOT NULL,
    previous_id uuid, fingerprint text NOT NULL, manifest_hash text NOT NULL,
    n bigint NOT NULL CHECK (n > 0)
) ON COMMIT DROP;
~~~

   For new periods previous_id is NULL. For corrections provide the exact
   old active ID, and repeat the unchanged companion ID as both id and
   previous_id. [004](../../sql/raw/004_publish_month.sql) checks both sources,
   one part per source, stored validation, row counts, file fingerprints,
   calendar coverage and expected pointers. It records new versions and
   updates only the requested month. Reusing an earlier inactive approval
   requires separate recovery review. Check all existing pointers, active
   monthly counts and the single reference before COMMIT. Roll back on any
   discrepancy. Rehearse 003 in a disposable copy before first deployment.
6. Reconcile active versions with python -m ingestion.reconcile_month --month
   for each month, then dbt build. Expect January unchanged, 59 service days,
   two national records, 1,965,004 plus the verified February count, one
   2026-12-26 snapshot and no fan-out. Event dates may extend the calendar.
   Run the reader checks before refreshing any consumer. The original
   M4-G SQL report describes a single release and is not a multi-month gate.

## Time and regression controls

Published delay remains primary. Compare local timestamps as supplied.
For March and October review differences around clock transitions, especially
one-hour gaps and repeated local times. No offset inference, deduplication
or automatic correction without source evidence. The selected point snapshot
cannot establish historical commercial service.

79 unit and 10 isolated PostgreSQL tests passed. Synthetic calendars cover
28/29/30/31 days, missing leap day, midnight, clock changes, schema drift and
prefix mismatches. The owner SQL test runs 004 in a rollback-only fixture
schema in railway_ingestion_test with a simulated approval table. It retains
59 active synthetic observations after replacement (87 stored), rejects stale
versions, partial input and wrong fingerprints. Migration 003 was not run.
The new dbt active_month_coverage test pairs complete service months with
one national record each. 78 tests ran on January in 51.69 s, 77 passed,
one known warning, six tagged baseline_2025_01. No real multi-month build yet.
The regenerated catalog covers 355 columns. January read-only reconciliation
confirmed all three pinned versions and original hashes in 15.32 s.
