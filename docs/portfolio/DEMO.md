# Video walkthrough | Belgian Railway Performance Analytics

Target length 2:30 at a conversational pace. Only read the quoted lines.
Before recording, open the GitHub architecture diagram and the refreshed
Desktop report. Hide account details and editor panes. Clear filters on all
three pages. Keep the decision brief open in a separate tab.

### 0:00–0:18 · The question

**Show** Executive Overview with the full year selected. Point to Observations.

> Where would you investigate major rail delays first? I used public Infrabel
> data to compare frequency and volume across Belgium in 2025. These 22.4 million
> records are observations. A train can appear at several points along its route.

### 0:18–0:40 · How the data reaches the report

**Switch** to the README diagram. Follow the flow from Python to SQL and Power BI.

> I used Python to archive and validate monthly files before loading PostgreSQL.
> I kept the original values and published approved versions. In dbt I built
> four dimensions and two facts. That separation lets me compare operational
> performance with the official national series without spreading monthly totals
> across individual observations.

### 0:40–1:05 · Executive Overview

**Return** to the first page. Select February 2025 in Reporting month. Point to
Major Arrival Delay Rate. Select October instead, then clear the slicer.
The fixed annual note should stay unchanged.

> February had the highest major arrival delay rate, 2.93 percent.
> October’s rate was lower at 2.79 percent, yet it recorded the most major
> delays, 54,547. A team looking at frequency might choose February.
> A team reviewing the largest workload would start with October.

### 1:05–1:34 · Operational Performance

**Open** Operational Performance. Point to EURST. Keep all relations selected.
Click Friday at 18:00 in the matrix, pause on Time Slot Details, then clear it.

> EURST accounts for nearly eleven percent of major delays, despite representing
> less than one and a half percent of eligible arrivals. I would compare its
> directions first. Looking across all relations, this Friday evening cell
> shows 8,393 major arrivals. Combining Thursdays and Fridays at this hour gives
> a rate of 3.84 percent, compared with 2.34 percent elsewhere.

### 1:34–2:03 · Network Performance

**Open** Network Performance. Use the operational point slicer to find Halle
with ID 504. Select its marker to populate Point Details. Clear both selections.

> This view plots operational points using their coordinates. For the annual
> investigation, I selected points with at least 50,000 eligible arrivals
> and a major delay rate of four percent or more. Ten qualified.
> At Halle, my SQL checks linked more than half of the 6,663 major arrivals
> to EURST. I would investigate these together. A late observation here
> does not tell us where the delay began.

### 2:03–2:30 · Decision and quality check

**Show** the four recommendations in the decision brief. Pause on the last one.

> Finally, I compared published delays with timestamps. In the second half
> of the year, roughly a third of eligible departures showed a discrepancy,
> yet only 1,374 crossed the six-minute threshold. I would audit those cases
> before changing any KPI. The deliverable is a shortlist of investigations,
> with the evidence and limitations behind each decision.
