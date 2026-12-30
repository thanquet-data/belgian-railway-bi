# Belgian Railway Performance Analytics

**Where should Belgian rail operations teams investigate major delays first?** I compared delay rates and volumes across locations, services and time slots.

[One-page decision brief (PDF)](docs/analysis/DECISION_BRIEF.pdf) · [Annual analysis](docs/analysis/2025_PERFORMANCE.md) · [SQL behind the findings](sql/analysis/annual_performance.sql)

## 2025 at a glance

| Recorded observations | Eligible arrivals | Arrivals ≥15 min late | National punctuality |
|---:|---:|---:|---:|
| 22,427,357 | 21,322,158 | 504,904 (2.37%) | 91.75% |

February had the highest major delay **rate** (2.93%). October had the highest **count** (54,547).

## Four decisions to investigate

1. **Trace EURST by direction.** This service label accounted for 1.37% of eligible arrivals and 10.94% of major delays.
2. **Start at Halle.** EURST accounted for 3,567 of Halle’s 6,663 major delays. Investigate both together to avoid double counting.
3. **Review Thursdays and Fridays at 18:00–18:59.** The major rate was 3.84% versus 2.34% elsewhere.
4. **Audit 1,374 departures.** Recalculating delays from timestamps moved these cases across the six-minute threshold in the second half of 2025.

## Power BI report

[Power BI project](powerbi/Rail.pbip) · [Model and refresh guide](powerbi/README.md)

### Executive Overview
Compare official monthly punctuality with operational arrival performance.

![Executive Overview showing 2025 punctuality and daily observation volumes](docs/portfolio/screenshots/executive-overview.png)

### Operational Performance
Inspect eligible arrivals by relation, direction, weekday and hour.

![Operational Performance showing the weekday and hour heatmap, relation ranking and delay distribution](docs/portfolio/screenshots/operational-performance.png)

### Network Performance
Compare point-level rates and volumes on a local geographic scatter plot.

![Network Performance showing operational point locations, ranking and delay rates by volume](docs/portfolio/screenshots/network-performance.png)

## From open data to decisions

```mermaid
flowchart TD
    A["Infrabel • Monthly CSV, national statistics, point reference"] --> B["Python • Stream, archive, validate SHA-256 and schema"]
    B --> C["PostgreSQL 17 in Docker • COPY into versioned raw batches"]
    C --> D["Approve and publish • Active views"]
    D --> E["dbt • Staging, business rules and tested marts"]
    E --> F["Power BI Import • 4 dimensions, 2 facts, 53 DAX measures"]
    E --> G["Independent SQL checks"]
    F --> H["Operational priorities and decision brief"]
    G --> H
```

**Verified delivery.** 365 service days, 11 dbt models, 78 passing dbt tests and one warning for 39 incomplete records. Annual Desktop refresh took about five minutes. [Evidence](docs/setup/ANNUAL_2025.md)

## Reproduce the checks

With Python 3.13 on Windows, run from the repository root:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests/unit
```

[Setup guide](START_HERE.md) · [GitHub Actions](.github/workflows/ci.yml) runs synthetic tests. The generic monthly command still needs an end-to-end trial on a new live month.

## Sources and interpretation

Infrabel Open Data · [Historical files](https://opendata.infrabel.be/explore/dataset/stiptheid-gegevens-maandelijksebestanden/) · [National series](https://opendata.infrabel.be/explore/dataset/nationale-stiptheid-per-maand/) · [Operational points](https://opendata.infrabel.be/explore/dataset/operationele-punten-van-het-netwerk/) · [Dataset licence: CC0](DATA_SOURCES.md)

One train can generate many observations. National and operational rates use different populations. The December 2026 point reference may differ from 2025. Counts cannot establish cancellations or causes. [KPI definitions](KPI_DICTIONARY.md)

Independent portfolio project. No affiliation with Infrabel or SNCB. The data licence applies to the source datasets. No separate software licence is included.
