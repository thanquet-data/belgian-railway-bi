# Belgian Railway Performance Analytics | Interactive Web Edition

Static 2025 companion to the validated Power BI model. Source data from Infrabel
Open Data (CC0). Plotly.js 4.4.0 runs locally under the MIT license.
No live database connection, credentials, map tiles or external scripts are needed.

## Preview

From the repository root on Windows run

```powershell
.\.venv\Scripts\python -m http.server 8000 --bind 127.0.0.1 --directory web
```

Open http://127.0.0.1:8000/ and use Ctrl+C to stop the server.
The portfolio embeds the production URL. A local preview of this folder alone
does not redirect that iframe.

## Local refresh and verification

Use the approved 2025 release, the existing virtual environment, local database
and ignored BI reader configuration. Run from the repository root.

```powershell
.\.venv\Scripts\python -B -m scripts.export_web
.\.venv\Scripts\python -B -m scripts.check_web
.\.venv\Scripts\python -B -m unittest discover -s tests/unit
```

Review all three files together before publishing. The generator runs a repeatable
read-only transaction. The independent check uses published signed delays and
eligibility to compare monthly totals, point and relation rankings, thresholds,
Monday midnight and a January EURST direction. Use normal Python without -O
so assertions remain enabled.

## Data layout

Each file is fetched once per session on first opening its tab.
The initial generation took 44.08 s. Sizes below are uncompressed bytes.

| File | Bytes | Grain |
| --- | ---: | --- |
| overview.json | 25,816 | Service date, separate official months and distinct point counts for year and each month |
| operations.json | 10,403,883 | Date × relation/direction pair, separate month × pair × service weekday × scheduled arrival hour |
| network.json | 2,160,441 | Month × pair × point |
| plotly.min.js | 4,715,471 | Shared chart runtime |

Daily metrics are calls, eligible arrivals, punctual arrivals, major arrivals,
eligible departures, punctual departures, major departures, positive eligible
arrival seconds and their count. Operational rows append six reported band
counts in early, exact, slight, significant, major and missing order.
Network rows carry calls, eligible arrivals and major arrivals. Slots carry
eligible and major arrivals. Indexes into pairs and points are local to the file.
The published national rates apply to individual months. The year uses summed
numerators divided by total official measurements. No rate uses averaged rates.

## Interaction checks

Month persists across tabs. Other filters are single-select and reset on tab
entry. Use the detail dropdowns as keyboard alternatives to selecting marks.
The summary always describes the full year. A blank denominator displays a dash.
Monday 00:00 should show 626 major out of 14,853. January EURST from Amsterdam
Centraal to London St Pancras should show 29 of 249. Genk with EURST has no calls.
Both top tens require 1,000 eligible arrivals after filtering. Ties use descending
volume then label. The 10,000 review line stays under filtering. Only the full
year displays the 50,000 and 4% priority list. Schematic points may overlap.

## Deployment

Choose GitHub Actions under repository Settings → Pages. The Railway web report
workflow publishes only web/ on relevant pushes to main or manual dispatch.
No custom secret or warehouse is required. Check the deployment at
https://thanquet-data.github.io/belgian-railway-bi/ before publishing the portfolio.
Check its iframe, full-page link and decision brief after deployment.
