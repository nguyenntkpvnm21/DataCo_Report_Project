# Q06-Q10 Logical MDX Contracts

Task 7 is BLOCKED by missing DataCo cube metadata and deployment. No executable `.mdx` is supplied because physical cube, hierarchy, member and measure unique names have not been verified. The contracts below are untested logical drafts. Bind them only after Task 6 records actual metadata. Never present CSV tables as Cube Browser or MDX output.

| Query | Rows and columns | Filter and computation | Order / control file | OLAP demonstration |
| --- | --- | --- | --- | --- |
| Q06 | Shipping Mode members; Total Orders, Eligible Orders, Eligible Actual Shipping Days, Average Actual Shipping Days | Default Order Date; totals include canceled; average uses eligible day sum / eligible count | Explicit mode ordering; shipping_baseline.csv | Pivot mode and measures; slice Order Year |
| Q07 | Shipping Mode members; Late Orders, Eligible Orders, Late Rate | Eligible late / eligible; no global status filter that changes Total Orders elsewhere | Rate descending; retain numerator/denominator; shipping_baseline.csv | Dice year + market + modes |
| Q08 | Market -> Region -> Country path members; eligible, late, rate | Country ranking after filtering eligible>=100. Region table uses all regions. No accidental global-country collapse | Rate descending, show eligible volume; ties require documented rule; Q08_regions_csv.csv and Q08_countries_csv.csv | Drill down Market/Region/Country and roll up; do not average child rates |
| Q09 | Order Year-Month members; total, eligible, late, rate | Order Date role; total includes canceled; rate uses eligible | Chronological year-month key; Q09_monthly_csv.csv | Roll up month to quarter/year; slice a year |
| Q10 | Transaction Type x Market; total, canceled, cancellation rate | All orders; canceled defined by Delivery Status=Shipping canceled | Consistent row/column totals recomputed from counts; Q10_cancellations_csv.csv | Pivot axes and dice time/market |

For each eventual query save: executable MDX, physical metadata version, endpoint/catalog/cube alias, execution timestamp, exact slicers, exported result table and genuine Cube Browser evidence. Verify same-scope counts first, then ratios with display rounding. Capture cross-tool differences rather than rounding mismatches away. Never guess that logical names such as Late Rate are deployed `[Measures]` names.
