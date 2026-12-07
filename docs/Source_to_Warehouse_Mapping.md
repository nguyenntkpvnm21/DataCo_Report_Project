# 2.6. Source-to-Warehouse Mapping

The ETL process reads 32 selected columns from `DataCoSupplyChainDataset_clean.csv` into `dbo.StgDataCo`. Staging retains the original column names for traceability. The selected data is then loaded into eight dimension tables and two fact tables.

Identifiers, financial values, negative profits, zero values, and shipping cancellations are preserved. Financial measures are taken directly from their corresponding source columns.

## 2.6.1. Source and Staging Mapping

The column names in the cleaned CSV and staging table are identical.

| CSV / staging column | Staging SQL type | Warehouse destination |
| --- | --- | --- |
| `Order Item Id` | `INT` | `FactOrderItem.OrderItemId` |
| `Order Id` | `INT` | `FactOrderItem.OrderId`; `FactOrderDelivery.OrderId` |
| `Customer Id` | `INT` | `DimCustomer.CustomerId` |
| `Customer Segment` | `NVARCHAR(100)` | `DimCustomer.CustomerSegment` |
| `Customer City` | `NVARCHAR(100)` | `DimCustomer.CustomerCity` |
| `Customer State` | `NVARCHAR(100)` | `DimCustomer.CustomerState` |
| `Customer Country` | `NVARCHAR(100)` | `DimCustomer.CustomerCountry` |
| `Product Card Id` | `INT` | `DimProduct.ProductId` |
| `Product Name` | `NVARCHAR(100)` | `DimProduct.ProductName` |
| `Category Id` | `INT` | `DimProduct.CategoryId` |
| `Category Name` | `NVARCHAR(100)` | `DimProduct.CategoryName` |
| `Department Id` | `INT` | `DimProduct.DepartmentId` |
| `Department Name` | `NVARCHAR(100)` | `DimProduct.DepartmentName` |
| `order date (DateOrders)` | `DATETIME2(0)` | Date component matched to `DimDate.FullDate` for `OrderDateKey` in both facts |
| `shipping date (DateOrders)` | `DATETIME2(0)` | Date component matched to `DimDate.FullDate` for `ShippingDateKey` in both facts |
| `Market` | `NVARCHAR(100)` | `DimDestination.Market` |
| `Order Region` | `NVARCHAR(100)` | `DimDestination.OrderRegion` |
| `Order Country` | `NVARCHAR(100)` | `DimDestination.OrderCountry` |
| `Order State` | `NVARCHAR(100)` | `DimDestination.OrderState` |
| `Order City` | `NVARCHAR(100)` | `DimDestination.OrderCity` |
| `Shipping Mode` | `NVARCHAR(100)` | `DimShippingMode.ShippingMode` |
| `Type` | `NVARCHAR(100)` | `DimTransactionType.TransactionType` |
| `Order Status` | `NVARCHAR(100)` | `DimOrderStatus.OrderStatus` |
| `Delivery Status` | `NVARCHAR(100)` | `DimDeliveryStatus.DeliveryStatus`; cancellation and eligibility indicators |
| `Days for shipping (real)` | `INT` | `FactOrderDelivery.ActualShippingDays` |
| `Days for shipment (scheduled)` | `INT` | `FactOrderDelivery.ScheduledShippingDays` |
| `Late_delivery_risk` | `BIT` | Used to derive `FactOrderDelivery.LateOrderCount` |
| `Order Item Quantity` | `INT` | `FactOrderItem.Quantity` |
| `Sales` | `DECIMAL(19,9)` | `FactOrderItem.SalesBeforeDiscount` |
| `Order Item Discount` | `DECIMAL(19,9)` | `FactOrderItem.DiscountAmount` |
| `Order Item Total` | `DECIMAL(19,9)` | `FactOrderItem.SalesAfterDiscount` |
| `Order Profit Per Order` | `DECIMAL(19,9)` | `FactOrderItem.ProfitAmount` |

Text values are converted to Unicode strings. Dates retain their time component in staging and are converted to dates when matching the date dimension. Financial columns retain nine decimal places, without rounding during loading or recalculating source amounts.

The staging table requires non-null values for `Order Item Id`, `Order Id`, `Customer Id`, and `Product Card Id`. Other staging columns allow SQL `NULL`. No additional missing-value imputation is introduced in this ETL stage. Conversion errors and truncation errors are configured to fail the component.

## 2.6.2. Dimension Keys and Fact Key Mapping

Seven dimensions use automatically generated `INT IDENTITY(1,1)` surrogate keys. `DimDate` uses an integer date key in `YYYYMMDD` format.

Dimension keys are resolved from staging values before loading the fact tables.

| Fact foreign key | Referenced dimension key | Matching rule | Fact tables |
| --- | --- | --- | --- |
| `OrderDateKey` | `DimDate.DateKey` | `CAST([order date (DateOrders)] AS DATE) = FullDate` | Both |
| `ShippingDateKey` | `DimDate.DateKey` | `CAST([shipping date (DateOrders)] AS DATE) = FullDate` | Both |
| `CustomerKey` | `DimCustomer.CustomerKey` | `[Customer Id] = CustomerId` | Both |
| `ProductKey` | `DimProduct.ProductKey` | `[Product Card Id] = ProductId` | FactOrderItem |
| `DestinationKey` | `DimDestination.DestinationKey` | Match all five location attributes | Both |
| `ShippingModeKey` | `DimShippingMode.ShippingModeKey` | `[Shipping Mode] = ShippingMode` | Both |
| `TransactionTypeKey` | `DimTransactionType.TransactionTypeKey` | `[Type] = TransactionType` | Both |
| `OrderStatusKey` | `DimOrderStatus.OrderStatusKey` | `[Order Status] = OrderStatus` | Both |
| `DeliveryStatusKey` | `DimDeliveryStatus.DeliveryStatusKey` | `[Delivery Status] = DeliveryStatus` | Both |

The destination match uses the complete combination of `Market`, `OrderRegion`, `OrderCountry`, `OrderState`, and `OrderCity`. Individual place names are not treated as globally unique identifiers.

All fact foreign keys are non-null and reference their corresponding dimension primary keys.

## 2.6.3. Generated Date Attributes

`DimDate` contains a continuous daily calendar covering the earliest to the latest date found in the order and shipping date columns.

| Destination column | SQL type | Generation rule |
| --- | --- | --- |
| `DateKey` | `INT` | Date represented as `YYYYMMDD` |
| `FullDate` | `DATE` | Each calendar date within the source date range |
| `CalendarYear` | `SMALLINT` | Year extracted from `FullDate` |
| `CalendarQuarter` | `TINYINT` | Quarter extracted from `FullDate` |
| `CalendarMonth` | `TINYINT` | Month extracted from `FullDate` |
| `DayOfMonth` | `TINYINT` | Day of month extracted from `FullDate` |

The same date dimension supports both order date and shipping date roles.

## 2.6.4. Fact Grain and Derived Measures

### FactOrderItem

Each row represents one unique `Order Item Id`. Quantity and financial measures retain the source values at this grain.

| Destination column | SQL type | Derivation rule |
| --- | --- | --- |
| `LineCount` | `TINYINT` | Constant value of `1` for each order item |

`ProfitAmount` stores the recorded profit for each source line. `Order Item Total` is retained directly as `SalesAfterDiscount`, rather than being replaced with a recalculation from sales and discount.

### FactOrderDelivery

Each row represents one unique `Order Id`. Order-level attributes are selected once per order after their consistency across order items has been checked. Shipping days are not summed across the item rows of the same order.

| Destination column | SQL type | Derivation rule |
| --- | --- | --- |
| `OrderCount` | `TINYINT` | Constant value of `1` |
| `CanceledOrderCount` | `TINYINT` | `1` when `Delivery Status = 'Shipping canceled'`; otherwise `0` |
| `EligibleOrderCount` | `TINYINT` | `0` for shipping cancellations; otherwise `1` |
| `LateOrderCount` | `TINYINT` | `1` when the order is eligible and `Late_delivery_risk = 1`; otherwise `0` |
| `EligibleActualShippingDays` | `INT` | `ActualShippingDays` for eligible orders; otherwise `0` |

These measures support the following calculations:

- **Late delivery rate:** `SUM(LateOrderCount) / SUM(EligibleOrderCount)`.
- **Average actual shipping days:** `SUM(EligibleActualShippingDays) / SUM(EligibleOrderCount)`.
- **Shipping cancellation rate:** `SUM(CanceledOrderCount) / SUM(OrderCount)`.

Division by zero must return an empty result or be handled explicitly. Percentage measures are formatted as percentages at the reporting layer.

## 2.6.5. Loading and Re-execution Rules

The staging table is cleared and reloaded on each execution. Dimension and fact loading uses lookups to insert records whose matching keys do not already exist.

| Table group | Existing-record matching rule |
| --- | --- |
| DimDate | `FullDate` |
| DimCustomer | `CustomerId` |
| DimProduct | `ProductId` |
| DimDestination | Complete five-attribute location combination |
| DimShippingMode | `ShippingMode` |
| DimTransactionType | `TransactionType` |
| DimOrderStatus | `OrderStatus` |
| DimDeliveryStatus | `DeliveryStatus` |
| FactOrderItem | `OrderItemId` |
| FactOrderDelivery | `OrderId` |

This loading strategy supports repeated execution against the fixed historical dataset without inserting duplicate keys. It does not update existing dimension or fact records when their source attributes or measures change.
