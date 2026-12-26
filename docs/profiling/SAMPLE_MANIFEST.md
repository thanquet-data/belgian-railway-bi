# M1-C sample manifest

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
