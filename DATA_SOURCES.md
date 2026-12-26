# Source register — initial version

Official portals identified; actual file downloads, record counts, source schemas and current access conditions still require verification. Always record the URL, retrieval time, covered period, format and license shown at acquisition.

| Source | URL | Role / grain |
| --- | --- | --- |
| Infrabel historical raw punctuality | https://opendata.infrabel.be/explore/dataset/stiptheid-gegevens-maandelijksebestanden/ | Monthly files; raw measured train stops; history described from 2019 |
| Infrabel daily J-1 | https://opendata.infrabel.be/explore/dataset/ruwe-gegevens-van-stiptheid-d-1/ | Previous-day observations, replaced regularly; archive and check requested service date |
| Infrabel national monthly punctuality | https://opendata.infrabel.be/explore/dataset/nationale-stiptheid-per-maand/ | Published aggregate; official measurement perimeter |
| Operational points | https://opendata.mons.be/explore/assets/operational-points-of-the-railway-network/explore/ | Geographic reference with PTCAR identifiers; verify matching and coverage |
| Infrabel monthly loss-of-punctuality causes | https://opendata.infrabel.be/explore/dataset/oorzaken-vertraging-per-maand/ | Aggregate scores/categories of responsibility; not individual causes |
| Infrabel monthly cancellations | https://opendata.infrabel.be/explore/dataset/maandelijks-afgeschafte-treinen-per-operator/ | Monthly counts by operator/type, with definitions that must be checked before combining old/new series |
| Official performance methodology | https://infrabel.be/fr/ponctualite | Reference for scope and punctuality definition |

Initial priority: historical raw files, the national indicator and the geographic reference. Defer daily J-1 ingestion to M6 and other monthly datasets until after the MVP.
Raw data normally includes service date, train number, point of measure, planned/actual times, delay seconds, line and operator; inspect sample before relying on any particular column or key.

Do not impute missing delays, infer cancellations from absent records, or map published monthly responsibilities to individual stops. No passengers or causal impact metrics without adequate additional data.
