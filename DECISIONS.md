# Decision log

| Status | Decision | Rationale |
| --- | --- | --- |
| Approved by owner | Belgian railway performance | Belgian public data and operations BI |
| Approved by owner | Windows, GitHub, balanced learning/delivery | Owner's profile |
| Target / validate setup | Python, PostgreSQL, Docker, SQL, dbt, Power BI, GitHub Actions | End-to-end portfolio; use local-first, phased introduction |
| Proposed | One month MVP, then scale | Prevent long debugging loops on large files |
| Proposed | Use source official aggregates alongside independently computed operational metrics | Avoid comparing incompatible populations |
| Proposed | Keep repository private until release review | Avoid premature disclosure of unfinished work or secrets |
| Open | Which persistence/refresh strategy for deployed pipeline | Local development first; CI runner is ephemeral |
| Open | Power BI publishing and PBIP format choice | Check local installation and account capabilities |
