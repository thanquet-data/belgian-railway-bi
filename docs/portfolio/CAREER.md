# Belgian Railway Performance Analytics | Application materials

## CV · Selected projects

**Belgian Railway Performance Analytics | Independent BI project**  
Power BI, DAX, SQL, PostgreSQL, Python, dbt, Docker, GitHub Actions

- Built a three-page Power BI report from 22.4 million Belgian rail observations across 365 service days. Reconciled weighted KPIs against independent SQL queries.
- Identified ten operational points for investigation and quantified how service labels and location-based priorities overlap.

## LinkedIn · Projects

**Where should a rail operations team investigate major delays first?**

I explored this question in an independent BI project using public Infrabel
data for Belgium. February 2025 had the highest major arrival delay rate.
October recorded the most major delays. Both results were useful, but they
pointed to different operational questions.

I built a Python pipeline to archive and validate monthly source files, loaded
them into PostgreSQL with Docker Compose and used dbt to build a dimensional
warehouse. I kept official national statistics separate from individual
observations so that selecting a location would not distort the national figure.

I designed three Power BI pages for executive, operational and geographic
analysis. Users can inspect the sample behind a weekday-hour cell or select
an operational point to see its eligible arrivals and major delays.

One finding changed how I framed my recommendations. Of 6,663 major arrivals
at Halle, 3,567 carried the EURST label. Adding the two groups would double
count some observations. I recommended a joint investigation of service mix
and direction before drawing conclusions about the location.

I also tested whether discrepancies between published delays and timestamps
changed KPI classifications, documented the limits of the data and prepared
a one-page decision brief. The repository includes reproducible SQL and
synthetic tests for continuous integration.

**Skills** — Power BI · DAX · Power Query · SQL · PostgreSQL · dbt · Python · GitHub Actions · Data quality · Decision support

## Interview introduction · About one minute

> I built an independent BI project around a practical question for Belgian
> rail operations. Where would you start investigating major delays?
> I worked from public Infrabel files covering all of 2025. My first decision
> was to define what a row means. A train can appear at several points, so
> I measured eligible arrivals instead of counting rows as trains.
>
> I used Python, PostgreSQL and dbt to build the warehouse, then created a
> three-page Power BI report. I verified the DAX measures with SQL.
> The most useful finding was the overlap between Halle and EURST.
> More than half of Halle’s major arrivals carried that label. I would look
> at directions and service mix before attributing the problem to Halle.
> That is the kind of BI work I enjoy, connecting reliable measures to a
> decision and explaining what the evidence can support.

## Ten interview questions and answers

### 1. What does one fact row represent?

One observation of a train at an operational point, identified by source
provenance. A train number alone cannot reliably identify a journey. Repeated
observations can reflect the same underlying disruption.

### 2. Why use two fact tables?

The operational fact contains 22,427,357 observations. The national fact
contains 12 monthly records. A shared month dimension filters both. Service
date, point and relation filter only observations. Joining a national record
to each observation would multiply its counts.

### 3. How did you calculate the annual major arrival delay rate?

I divided 504,904 eligible arrivals at least 900 seconds late by 21,322,158
eligible arrivals, giving 2.37%. Eligibility requires both timestamps and a
published delay. I used DAX DIVIDE so an empty denominator returns blank.
A simple average of monthly percentages would give small months too much weight.

### 4. How do you explain the difference between 91.65% and 91.75%?

91.65% is the share of eligible arrival observations under 360 seconds.
91.75% comes from the official national counts, 1,199,775 divided by 1,307,673.
Different populations make the two rates unsuitable as substitutes.

### 5. How did you handle changing source schemas?

September introduced OP1_COD. The original contract rejected the unexpected
field. After review, I supported the 22-field contract and kept the new code
as text. Older files retain null for an absent column. An empty field remains
empty. I did not infer its business meaning.

### 6. What prevents a retry from duplicating data?

I use file hashes, versioned batches, transactional loads and an explicit
active selection. A replay can reuse an existing version. I tested replay,
rollback and rejection of partial batches in isolated PostgreSQL. Approval
and downstream dbt execution are separate recovery steps.

### 7. Why did you choose 50,000 arrivals and 4% for the annual review?

I compared five volume floors. At 50,000 and 60,000 the same ten points
qualified. They retained 79.72% of major events in the original 10,000-volume
screen. The cutoffs are project choices. I also looked at high-volume points
below 4%, including Bruxelles-Midi.

### 8. How did you check whether timestamp discrepancies mattered?

I counted threshold crossings as well as differences in seconds. In the
second half, 33.57% of eligible departures disagreed, but only 1,374 switched
sides of the six-minute boundary. I retained published delays and recommended
reviewing those crossings. The underlying cause is unresolved.

### 9. How did you validate Power BI and handle refresh performance?

I compared DAX results with read-only SQL by month, on totals and under
filters. The annual refresh succeeded in about five minutes after I replaced
Power Query navigation for the observation fact with a direct 31-column SQL
projection. The original cyclic-reference cause was never proven. I have
no controlled before-and-after performance benchmark for that change.

### 10. What would you validate before using this operationally?

I would run the generic monthly command on a newly authorized live period,
verify historical point validity and obtain incident or service logs.
The annual release was executed, and the synthetic CI workflow ran successfully.
The newer generic command has not yet handled a fresh live month end to end.
I would measure outcomes before claiming operational or financial benefits.
