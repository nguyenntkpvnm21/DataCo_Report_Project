# Natural Keys SSAS Validation Notes

The validation workbook contains ninety CSV-derived expectations across seven groups. `scripts/chau_ssas_reference.py` generates the expectations and matching SELECT/CTE reference SQL for DataCoDW_NaturalKeys. `analysis/business_questions.json` is the official business definition. Country-path tests check hierarchy identity, not a requirement to rank countries for Q08.

| Group | Cases | Purpose |
| --- | ---: | --- |
| SV-01 | 8 | Unfiltered item money/counts/quantity and order count |
| SV-02 | 6 | Main-sales money, distinct orders and AOV |
| SV-03 | 14 | January 2017 under each of the two date roles |
| SV-04 | 6 | ProductId 403 main-sales values and unrelated-delivery behavior |
| SV-05 | 16 | Four distinct Estados Unidos hierarchy paths |
| SV-06 | 30 | Four Shipping Modes and grand total, counts and ratios |
| SV-07 | 10 | Ratios and canceled-only zero-denominator behavior |

`reports/ssas_validation/saved_observations.json` records values actually visible in the named existing Natural Keys screenshots and image hashes. It does not invent execution times or claim a new runtime capture. `saved_comparisons.json` maps each test to its exact filter/grain context and evidence. The workbook contains the same results.

Status meanings: PASS (saved evidence) is an exact visible integer match; PARTIAL (saved display) matches the screenshot's rounded precision but leaves the strict full-precision comparison open; NOT VERIFIED has no sufficiently matching observation. Source expectations always retain their exact Decimal values. A saved ratio rounded to 57.31% does not prove a 1e-12 comparison. No blanket promotion of all ninety cases is permitted.

Reproduce offline with `docs/Chau_Validation_Run_Guide.md`. References and screenshot observations are separate inputs. A changed context hash or changed evidence image fails comparison. All tests, including unverified ones, retain their expectation and purpose.

The Windows-authenticated runtime capture at `84a7077` covers all ninety contexts. The [approved precision rule](../reports/runtime_acceptance/2026-12-21/SSAS_Tolerance_Proposal.md) gives **56 exact PASS and 34 numerical-tolerance PASS**. The latter include 19 ratios tested with the existing bound, fourteen Double monetary sums, and Product 403 AOV with the approved propagated sales bound. The [runtime archive](../reports/runtime_acceptance/2026-12-21/README.md) retains the original live assessment of 75 PASS, 14 PARTIAL and 1 FAIL. The historical workbook and screenshot comparisons retain their original assessment.
