# Approved SSAS precision acceptance

The project owner approved this criterion for the archived 90 runtime observations. The official result is **56 exact PASS and 34 numerical-tolerance PASS**. The original assessment stays at **75 PASS, 14 PARTIAL and 1 FAIL**. Expected values, baseline, workbook and the generic verifier for new observations remain unchanged.

## Match types

| Match | Requirement |
| --- | --- |
| Exact | The observed and expected values are equal. Integer counts, identifiers, hierarchy keys and required blanks remain exact. Other tests retain their existing criterion, including the existing `1e-12` rule for ratios outside the named AOV exception. |
| Numerical tolerance | A finite `Double` from the correct query and context is within the independently computed scale-dependent bound. The corresponding SQL DECIMAL aggregation must match its CSV control exactly. For AOV the order count must match exactly and the result must be consistent with the observed Double numerator divided by that count. |
| Displayed precision | The observed and expected amounts round to the same two decimal places in source units. This check alone cannot establish numerical agreement. The 15 cases under the newly approved criterion must meet both the numerical and displayed-precision checks. |

## Approved bound

Let `u = 2^-53` be binary64 unit roundoff, `n` the number of item rows in the exact query scope, `S = SUM(ABS(value))` over that scope, and `gamma(m) = m*u / (1 - m*u)`. Compute `S` from exact CSV decimals and verify the signed sum against the actual SQL DECIMAL result and the existing reference.

- For the 14 captured Double monetary sums use `T = min(0.001, gamma(n+1) * S)`. The `n+1` allowance covers Double conversion and accumulation under the ordinary floating-point sum model. Using the sum of absolute inputs accounts for positive/negative cancellation. `0.001` is a ceiling of one tenth of a two-decimal display unit. A different aggregation path or a missing control requires a new review rather than widening the ceiling.
- For **SV-04-05** use `T = min(0.001, (gamma(n+1) * S_sales) / N + 2*u*ABS(expected_AOV))`, where `N` is the exact distinct order count. This propagates the numerator's error budget and allows binary64 division rounding. It applies to this money-per-order measure in this captured context. It does not relax the criterion for percentage rates.

## Application to the captured data

All 14 monetary deltas are nonzero, from `1.7e-10` through `7.71e-7`, with context budgets from approximately `1.74e-7` through `7.37e-4`. Each context passes its own budget and matches the published two-decimal amount. SV-04-05 has 21,263 item inputs and 17,954 distinct orders. It returned `138.345366022507` against `138.3453660225041773420964688`, a difference of approximately `2.82e-12` against the approved propagated budget of approximately `3.27e-10`. Its observed AOV agrees with the observed cube sales numerator divided by the exact order count within division rounding. Both values display as `138.35`.

The preview explicitly rejected synthetic deviations beyond each computed budget, values above the hard ceiling, a one-hundredth-unit error, and nonfinite values. It also rejected a `0.00101` difference in a profit value whose displayed amount stayed identical. A one-order error and the wrong Q02 geography denominator remain strict failures under their existing criteria. These are offline checks of the proposal, not additional production observations.

The 34 numerical matches comprise 19 ratios under the existing `1e-12` rule, 14 Double monetary sums under the approved sum bound, and the one AOV case under the approved propagation rule. The 56 exact passes include the required blank and unrelated-measure behavior checks. See the [original assessment](ssas_90_original.json) and the `official_evaluation` section of [the comparison record](ssas_90_preview.json), which also preserves the pre-approval preview.
