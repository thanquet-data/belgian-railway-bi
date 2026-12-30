# Network Performance | M5-F

The three slicers filter four KPIs, both native scatter charts, the ranking and
the detail panel. Clicking a marker, a scatter point or a ranked row targets
only the detail cards. Clear the selection before changing scope.
Use [reader SQL](checks/network.sql) for the original January–February baseline.
The 10,000 line remains a review screen under slicers. For all of 2025,
apply the [annual shortlist](../docs/analysis/2025_PERFORMANCE.md) of 50,000+
eligible arrivals at 4% or more. The subtitle states both rules.

## Geography

The approved 26 December 2026 snapshot contains 1,359 unique point keys,
public IDs and coordinate pairs. No null coordinates or points outside
49.4–51.6 N and 2.4–6.5 E. This broad envelope checks plausibility only.
Coordinates are schematic. Neither precise location nor historical validity
in 2025 is assured. Do not infer railway paths, journeys or commercial stops.
Use the public name with its ID for a unique label in the selected snapshot.

All 3,487,225 calls map to 635 points. Classes include 302 Station, 323 Stop
in open track, 5 Service stop, 4 Service installation and 1 Grid. OOSTENDE-T.W.
[1689] has one call without an eligible arrival. Keep it in volume KPIs.
The geographic scatter requires positive eligible volume (634 points).
The performance scatter requires at least 1,000 eligible arrivals (583 points).
The ranking retains its existing minimum. Volume KPIs include all calls.
Overlapping markers can obscure individual points. Use the point slicer.

## Priority screening

Divide major arrivals (published delay >= 900 seconds) by eligible arrivals
within the current selection. The joint release has 84,422 / 3,313,810.
January has 628 points and 42,052 / 1,869,060. February has 629 and
42,370 / 1,444,750. Distinct point counts are not additive.

Eligible volume has median 3,719 and 90th percentile 9,604. At minimum
volumes 500, 1,000 and 2,000 the ranking pool contains 600, 583 and 480
points. The chosen 1,000 retains 99.52% of eligible volume and limits one
threshold change to 0.1 percentage point. Reapply after filters. Rank by
unrounded rate, then volume descending and label ascending. Small selections
can legitimately yield fewer than ten rows. No statistical independence assumed.

| Point | ID | Eligible | Major | Rate (%) |
|---|---:|---:|---:|---:|
| HERGENRATH | 825 | 2876 | 321 | 11.161 |
| GENK | 1670 | 1054 | 107 | 10.152 |
| NOORDERKEMPEN | 1839 | 4913 | 443 | 9.017 |
| ANTWERPEN-OOST | 61 | 1151 | 80 | 6.950 |
| ANTWERPEN-DAM | 38 | 1149 | 79 | 6.876 |
| ANTWERPEN-LUCHTBAL | 764 | 10309 | 696 | 6.751 |
| CHENEE | 266 | 7084 | 439 | 6.197 |
| MORTSEL-OUDE GOD | 866 | 11844 | 663 | 5.598 |
| HALLE | 504 | 20111 | 1115 | 5.544 |
| ESSEN | 376 | 3475 | 182 | 5.237 |

Upper-right screening uses 10,000 eligible arrivals (near the pooled 90th
percentile) and 4% major rate. The 15 qualifying points account for 12,678
major arrivals among 273,500 eligible. Screen only, not an official standard.
Volume depends on period length. Reassess before extending the window.

## Local coordinate view

Azure Maps required an organizational sign-in in this installation. Both
charts now use native scatter visuals. No map tiles, geocoding, account
configuration or new geographic data are needed. This is a schematic view.
The unique Point label groups the coordinates. Average longitude and
latitude each operate on a single dimension row. North is up and east right.
The fixed ranges 0.5–8.2 E and 49.4–51.6 N preserve context under selection.
At 50.5 degrees north, 7.7 × cos(50.5°) / 2.2 gives an approximate target
plot aspect ratio of 2.23. Actual inner margins vary with Desktop rendering.
Recheck bounds for future snapshots. No railway alignments are inferred.

[Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) provides
public-domain boundaries. No boundary file was downloaded. A static plot
image would need reprojection and alignment checks after layout changes.

The performance scatter uses an integer count above 999. Its automatic
Y maximum allows filtered rates to exceed the current peak of 11.161%.
Dashed amber lines mark 10,000 and 0.04. Translucent shading overlaps in
the upper right. Points on the lines qualify. These thresholds do not apply
to the four main cards.

## Desktop checks

1. Reopen Rail.pbip. Refresh if needed to process Point label. Check both
   months and reset all slicers. Compare KPI counts and ranking above.
2. Open without signing in. Check longitude runs west to east, latitude
   south to north, and bubble size follows Eligible Arrivals. If colours
   are uniform try Format visual > Markers > Color > fx > Field value >
   Network Point Color if available. Use tooltips to verify the rates.
   Expect grey below 1,000, otherwise teal below 2%, blue below 4%, amber above
   or equal to 4%. If blocked, record the error without altering tenant settings.
3. Click HALLE [504] in each visual. Expect 20,111 and 1,115 / 5.54% in
   Point Details. Verify the four KPI cards remain stable. Clear the click.
4. Filter to OOSTENDE-T.W. and check the blank rate. Test month plus relation,
   reduced rankings, then reset. Check both reference lines and automatic Y range.

Offline checks covered field references, both thresholds, reference values,
16 rectangles, 72 interaction entries and absence of Azure Maps visuals.
The owner approved the local view without sign-in and confirmed the 15-point
totals against SQL in [M5-G](VALIDATION.md).
