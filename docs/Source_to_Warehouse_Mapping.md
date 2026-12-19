# Natural Keys Source-to-Warehouse Mapping

Active schema: `sql/14_Export_DW_NaturalKeys.sql`; database `DataCoDW_NaturalKeys`. Ten dimensions, one physical FactOrderItem, eleven PKs and eleven FKs, no IDENTITY. Dataset: 53 columns; each Flat File Source exposes 32 selected columns. Monetary source values are retained, not recomputed.

## Natural keys and relationships

- DimDate.FullDate (DATE) serves OrderDate and ShippingDate roles.
- CustomerId, ProductId, CategoryId and DepartmentId are their dimension business keys.
- DimDestination PK uses Market, OrderRegion, OrderCountry, OrderState and OrderCity together.
- ShippingMode, TransactionType, OrderStatus and DeliveryStatus use their text labels as PKs.
- DimCategory.DepartmentId -> DimDepartment; DimProduct.CategoryId -> DimCategory.
- FactOrderItem has nine FK constraints: two Date roles, Customer, Product, composite Destination and four label dimensions. Its PK is OrderItemId; OrderId repeats normally.

## Direct source mappings

| CSV field | Warehouse destination | Rule |
| --- | --- | --- |
| Order Item Id | FactOrderItem.OrderItemId | INT primary key; one line item |
| Order Id | FactOrderItem.OrderId | INT; distinct count for orders |
| Customer Id | DimCustomer.CustomerId; FactOrderItem.CustomerId | INT natural key |
| Customer Segment / City / State / Country | DimCustomer.CustomerSegment / CustomerCity / CustomerState / CustomerCountry | Source descriptors by CustomerId |
| Product Card Id | DimProduct.ProductId; FactOrderItem.ProductId | INT natural key |
| Product Name | DimProduct.ProductName | Source label |
| Category Id / Category Name | DimCategory.CategoryId / CategoryName; DimProduct.CategoryId | Natural key and snowflake parent |
| Department Id / Department Name | DimDepartment.DepartmentId / DepartmentName; DimCategory.DepartmentId | Natural key and snowflake parent |
| order date (DateOrders) | FactOrderItem.OrderDate | Convert timestamp to DATE; references DimDate.FullDate |
| shipping date (DateOrders) | FactOrderItem.ShippingDate | Convert timestamp to DATE; references DimDate.FullDate |
| Market / Order Region / Order Country / Order State / Order City | DimDestination and the same five FactOrderItem columns | Complete five-part key; do not use city/country label alone |
| Shipping Mode | DimShippingMode.ShippingMode; FactOrderItem.ShippingMode | Retain exact label values |
| Type | DimTransactionType.TransactionType; FactOrderItem.TransactionType | Retain label; distinct from status |
| Order Status | DimOrderStatus.OrderStatus; FactOrderItem.OrderStatus | Keep CANCELED separate from delivery cancellation |
| Delivery Status | DimDeliveryStatus.DeliveryStatus; FactOrderItem.DeliveryStatus | Shipping canceled defines analytical eligibility |
| Order Item Quantity | FactOrderItem.Quantity | INT; additive by item |
| Sales | FactOrderItem.SalesBeforeDiscount | DECIMAL(19,9); direct source |
| Order Item Discount | FactOrderItem.DiscountAmount | DECIMAL(19,9); direct source |
| Order Item Total | FactOrderItem.SalesAfterDiscount | DECIMAL(19,9); direct source |
| Order Profit Per Order | FactOrderItem.ProfitAmount | DECIMAL(19,9); recorded item profit |
| Days for shipping (real) | FactOrderItem.ActualShippingDays | INT; deduplicate to order grain before shipping aggregation |
| Days for shipment (scheduled) | FactOrderItem.ScheduledShippingDays | INT; same order-grain rule |
| Late_delivery_risk | FactOrderItem.LateDeliveryRisk | BIT; target/outcome, not early-prediction feature |
| (generated) | FactOrderItem.LineCount | TINYINT default 1; CHECK LineCount=1 |

## Implemented SQL column types

The following column declarations are extracted from the actual exported schema; all are NOT NULL.

### DimCategory

| Column | SQL type |
| --- | --- |
| CategoryId | INT |
| CategoryName | NVARCHAR(100) |
| DepartmentId | INT |

### DimCustomer

| Column | SQL type |
| --- | --- |
| CustomerId | INT |
| CustomerSegment | NVARCHAR(100) |
| CustomerCity | NVARCHAR(100) |
| CustomerState | NVARCHAR(100) |
| CustomerCountry | NVARCHAR(100) |

### DimDate

| Column | SQL type |
| --- | --- |
| FullDate | DATE |
| CalendarYear | SMALLINT |
| CalendarQuarter | TINYINT |
| CalendarMonth | TINYINT |
| DayOfMonth | TINYINT |

### DimDeliveryStatus

| Column | SQL type |
| --- | --- |
| DeliveryStatus | NVARCHAR(100) |

### DimDepartment

| Column | SQL type |
| --- | --- |
| DepartmentId | INT |
| DepartmentName | NVARCHAR(100) |

### DimDestination

| Column | SQL type |
| --- | --- |
| Market | NVARCHAR(30) |
| OrderRegion | NVARCHAR(60) |
| OrderCountry | NVARCHAR(100) |
| OrderState | NVARCHAR(100) |
| OrderCity | NVARCHAR(100) |

### DimOrderStatus

| Column | SQL type |
| --- | --- |
| OrderStatus | NVARCHAR(100) |

### DimProduct

| Column | SQL type |
| --- | --- |
| ProductId | INT |
| ProductName | NVARCHAR(100) |
| CategoryId | INT |

### DimShippingMode

| Column | SQL type |
| --- | --- |
| ShippingMode | NVARCHAR(100) |

### DimTransactionType

| Column | SQL type |
| --- | --- |
| TransactionType | NVARCHAR(100) |

### FactOrderItem

| Column | SQL type |
| --- | --- |
| OrderItemId | INT |
| OrderId | INT |
| OrderDate | DATE |
| ShippingDate | DATE |
| CustomerId | INT |
| ProductId | INT |
| Market | NVARCHAR(30) |
| OrderRegion | NVARCHAR(60) |
| OrderCountry | NVARCHAR(100) |
| OrderState | NVARCHAR(100) |
| OrderCity | NVARCHAR(100) |
| ShippingMode | NVARCHAR(100) |
| TransactionType | NVARCHAR(100) |
| OrderStatus | NVARCHAR(100) |
| DeliveryStatus | NVARCHAR(100) |
| Quantity | INT |
| SalesBeforeDiscount | DECIMAL(19, 9) |
| DiscountAmount | DECIMAL(19, 9) |
| SalesAfterDiscount | DECIMAL(19, 9) |
| ProfitAmount | DECIMAL(19, 9) |
| ActualShippingDays | INT |
| ScheduledShippingDays | INT |
| LateDeliveryRisk | BIT |
| LineCount | TINYINT |

## Order-level analysis and loading

OrderDelivery is a DISTINCT Named Query in DSV_DataCoDW_NaturalKeys, built from FactOrderItem order attributes. It generates OrderCount, CanceledOrderCount, EligibleOrderCount, LateOrderCount and EligibleActualShippingDays. It is not a physical table or SQL Server view. Its measure group has no Product relationship.

SSIS loads the clean CSV directly, clearing targets and loading dimensions before the fact. Multicast, Sort duplicate removal and Data Conversion are used; no staging, surrogate-key Lookup or Derived Column is used. Calendar rows are generated for 2015-01-01 through 2018-02-06. The internal Flat File output caption `Shipping Mode ` contains a terminal space; it is existing metadata, not a trailing character in the CSV values, and mappings are preserved.

Official question definitions: `analysis/business_questions.json`. Retain cancellations/negative/zero values in storage. Q01-Q05 exclude Shipping canceled at analysis time; order eligibility is built into delivery measures.
