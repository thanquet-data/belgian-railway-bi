# Sample manifest

## M1-C original samples

Infrabel Open Data, Explore API v2.1. All three datasets use [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) under the [portal license](https://infrabel.opendatasoft.com/pages/license/). See the [source register](../../DATA_SOURCES.md) for publisher metadata.

One successful anonymous GET per source, HTTP 200, uncompressed JSON. Times mark completion in UTC. Counts refer to entries in `results`, excluding envelope metadata. Each file preserves the complete response body byte for byte, including the envelope. Local paths are relative to the repository root and excluded from Git.

| Sample | Retrieved UTC | Observed period | Records | Bytes |
| --- | --- | --- | ---: | ---: |
| Daily J-1 | 2026-12-26T12:29:16Z | 2026-12-25 | 100 | 51898 |
| National monthly | 2026-12-26T12:29:16Z | 2025-01 | 1 | 289 |
| Operational points | 2026-12-26T12:29:17Z | Snapshot retrieved 2026-12-26, validity period unknown | 50 | 37566 |

## Requests and SHA-256

### Daily J-1

- [Request](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/ruwe-gegevens-van-stiptheid-d-1/records?limit=100) — first page, `limit=100`, no filter.
- `data/raw/daily_punctuality/sample_20261226.json`
- `3c4d98f581c99e16e3554ce4c6e4fcabd587764aff245eaa133f7ebcdf4c4727`
- All 100 departure dates (`datdep`) match the previous calendar day. Christmas Day is a public holiday. Service patterns may differ from ordinary weekdays. No holiday effect was measured. The daily dataset is replaced regularly.

### National monthly

- [Request](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/nationale-stiptheid-per-maand/records?where=maand%3Ddate%272025-01-01%27&limit=1) — `where=maand=date'2025-01-01'`, `limit=1`. Returned `maand` equals `2025-01`.
- `data/raw/monthly_punctuality/sample_20261226.json`
- `24c2dcc13db06ef9095dfe7aae281a04e2470586305ba331a9ca2c0459b0a67d`
- Published national aggregate. The historical stop CSV was not requested.

### Operational points

- [Request](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/operationele-punten-van-het-netwerk/records?limit=50) — first page, `limit=50`, no filter.
- `data/raw/operational_points/sample_20261226.json`
- `1aac5bb3dca602f2e40c672fc7b148f29c46e0817e894cbbe39a6d20b93e6fa8`
- No historical validity or overlap with the daily sample established.

## Controls and limits

Each declared Content-Length was checked before reading. Reads were capped at 5,242,880 bytes per source and each actual body length matched the header. Sizes exclude HTTP headers and transport overhead. No derived CSV was created.

All requests used default ordering and no offset. First pages are convenience samples. Repeating the URLs may return different records or ordering. Use the archived bytes and hashes for exact reproduction. These extracts cannot establish network-wide patterns or support comparisons across periods.

## M1-F operational points supplement (2026-12-26 UTC)

[Infrabel API, first page](https://opendata.infrabel.be/api/explore/v2.1/catalog/datasets/operationele-punten-van-het-netwerk/records?order_by=ptcarid%20asc&limit=100&offset=0). Same CC0 license as above. Replace offset as listed. The initial 50 records covered only three daily names. These 14 original JSON bodies are stored separately under `data/raw/operational_points/full_20261226/`. Never append the original sample to them.

14 HTTP 200 responses ordered by text ptcarid, no filters. Each returned total_count 1359. Cumulative body bytes 1,036,262 (1,073,828 including the earlier sample). Each declared size was checked against the remaining 5 MiB budget and the actual read length. Snapshot validity on other dates is unknown. The API does not guarantee an atomic snapshot across requests.

| File | Offset | UTC | Rows | Bytes | SHA-256 |
| --- | ---: | --- | ---: | ---: | --- |
| 0000.json | 0 | 12:58:21 | 100 | 75910 | `67f5b49981b3bff48734d00343e77c6bbffedb9711b92acae03d9149485bc15e` |
| 0100.json | 100 | 12:58:21 | 100 | 76181 | `b2316b3cd0c992b2134389585d40defa5578eaea566ecb90e908651d811f0c09` |
| 0200.json | 200 | 12:58:22 | 100 | 75310 | `a73b42cb0b092a1e151035ccbd7c80a61549932934f6e5bea0f088183ce73e83` |
| 0300.json | 300 | 12:58:22 | 100 | 75701 | `17acb44af6c8e2f9f6a64e866424354c2b48cb48df871201f22ad61ccffd615e` |
| 0400.json | 400 | 12:58:23 | 100 | 74217 | `bf0923a4aab1a2b4727283529b75c77b75efe43740162857570a7ed3b2fe588f` |
| 0500.json | 500 | 12:58:24 | 100 | 74860 | `bf4c215377329dffd08d295027788c18266f60efe7875235f924d2c2b1788739` |
| 0600.json | 600 | 12:58:25 | 100 | 74976 | `9deeaf14978dbb960adacd5b58bbff2108734206b3a778f05f1745baba4a4ea7` |
| 0700.json | 700 | 12:58:25 | 100 | 74510 | `4f784844a961f070bd14dccf672ec7417f8d843021b70b49089d2d53a3950f05` |
| 0800.json | 800 | 12:58:26 | 100 | 76790 | `400e91cf4b835d5dc894bba20ba647f6f197bff9c5e5d183ea019c85b96ccdaa` |
| 0900.json | 900 | 12:58:26 | 100 | 76444 | `cfa92a57570c5c331548c0ed7aff9a625a65869bae7786083eba445a53c5500b` |
| 1000.json | 1000 | 12:58:27 | 100 | 76492 | `5ea07f9327f04765800a20f78c310bc9fdaac12460dd58719c901357302403c0` |
| 1100.json | 1100 | 12:58:27 | 100 | 78629 | `0d190290c9cf75bf35ef7f6de7cb4cdcfba5ca646d70bf11449388864743dedd` |
| 1200.json | 1200 | 12:58:28 | 100 | 79472 | `37623bafcdb2dd4903caf095d071df92345ab37d3021cd568ad661958190743d` |
| 1300.json | 1300 | 12:58:29 | 59 | 46770 | `48094b33204b892243376141220d7f066dfedaae13af0b88e1b62267b64da0db` |
