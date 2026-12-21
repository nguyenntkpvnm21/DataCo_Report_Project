# Natural Keys SSIS Validation Results

## Scope and evidence

The current implementation is DataCoDW_NaturalKeys, using Master_ETL_NaturalKeys with two child packages, ten dimensions and one physical fact. Recorded Natural Keys execution is shown in docs/images/SSIS_Master_NaturalKeys_Success.png. This synchronization did not build or run ETL. The earlier three-task staging Master_ETL acceptance is historical and is retained separately.

The following expectations were independently recomputed from the clean CSV. Existing Natural Keys screenshots show corresponding stored counts and financial/delivery totals. Image agreement is saved evidence at visible precision; it is not a fresh database query.

## Dimension populations

| Dimension | CSV-derived expected rows |
| --- | ---: |
| DimCustomer | 20652 |
| DimProduct | 118 |
| DimCategory | 51 |
| DimDepartment | 11 |
| DimShippingMode | 4 |
| DimTransactionType | 4 |
| DimOrderStatus | 9 |
| DimDeliveryStatus | 4 |
| DimDate | 1133 |
| DimDestination | 3772 |

Evidence: docs/images/SSIS_10Dims_Counts.png and docs/images/DataCo_DW_NaturalKeys_Schema.png.

## Item and financial controls

| Measure | Full dataset | Main sales excluding Shipping canceled |
| --- | ---: | ---: |
| LineCount | 180519 | 172765 |
| DistinctOrderId | 65752 | 62897 |
| Quantity | 384079 | 367591 |
| SalesBeforeDiscount | 36784735.013379846 | 35214429.653478296 |
| DiscountAmount | 3730378.402592569 | 3569808.322443083 |
| SalesAfterDiscount | 33054402.380216615 | 31644665.075944044 |
| ProfitAmount | 3966902.974050357 | 3806420.633869131 |

33784 negative-profit item rows remain. Source money uses DECIMAL(19,9); exact expected values are retained above. Saved financial SQL image: docs/images/SSIS_FactOrderItem_FinancialValidation.png.

## Order-level delivery controls

These are computed once per OrderId, not per item.

| Measure | Expected |
| --- | ---: |
| OrderCount | 65752 |
| CanceledOrderCount | 2855 |
| EligibleOrderCount | 62897 |
| LateOrderCount | 36048 |
| NonLateOrderCount | 26849 |
| ActualShippingDays | 230191 |
| ScheduledShippingDays | 192931 |
| EligibleActualShippingDays | 220235 |
| LateDeliveryRate | 0.5731274941571140117970650428 |
| AverageActualShippingDays | 3.501518355406458177655532060 |
| ShippingCancellationRate | 0.04342073244920306606643143935 |

Saved SQL evidence: docs/images/SSIS_FactOrderItem_DeliveryValidation.png. Corresponding SSAS evidence: docs/images/SSAS_NaturalKeys_DeliveryValidation.png.

## Structural checks and limitations

The exported schema defines eleven PKs, eleven FKs, zero IDENTITY columns and one LineCount CHECK. The [21 December runtime capture](../reports/runtime_acceptance/2026-12-21/README.md) confirmed the project table counts, enablement and trust of the current FKs and CHECK, and the aggregate warehouse controls. All three packages passed `DTExec /Validate`. The review did not independently compare every warehouse row against the CSV or test Natural Keys rerun stability.

Offline source labels have no hidden controls or edge whitespace. The package delimiter metadata is CRLF. The live SQL capture also confirmed the exact bytes of the four standard Shipping Mode labels.

## Historical staging implementation

The full earlier report is docs/legacy/SSIS_Validation_Results_Staging.md. Reports/validation/ssis_acceptance retains the original first-run SQL/fingerprints and operator-confirmed successful repeat. No second-run evidence was required or created, and post-repeat data was not independently verified. This historical evidence belongs to DataCoDW, not to Natural Keys.
