-- Chau review queries. Connect to DataCoDW explicitly with sqlcmd -d DataCoDW.
-- Read only: no database creation, data loading, DDL, temp tables or configuration changes.
-- Save the complete output with timestamp, endpoint alias and clean CSV SHA-256.

SELECT N'Execution context' AS ResultSet, SYSUTCDATETIME() AS ObservedUTC,
       DB_NAME() AS DatabaseName, @@SERVERNAME AS ServerAlias;

-- 1. Full and main-sales staging controls. Exact decimal sums, no float conversions.
WITH Scopes AS (
 SELECT N'Full Dataset' AS Scope, s.* FROM dbo.StgDataCo AS s
 UNION ALL
 SELECT N'Main Sales Scope', s.* FROM dbo.StgDataCo AS s
 WHERE s.[Delivery Status] <> N'Shipping canceled'
)
SELECT Scope, COUNT_BIG(*) AS ItemRows, COUNT(DISTINCT [Order Item Id]) AS DistinctItems,
 COUNT(DISTINCT [Order Id]) AS DistinctOrders,
 SUM(CAST([Order Item Quantity] AS BIGINT)) AS Quantity,
 SUM([Sales]) AS GrossSales, SUM([Order Item Discount]) AS Discount,
 SUM([Order Item Total]) AS SalesValue, SUM([Order Profit Per Order]) AS Profit
FROM Scopes GROUP BY Scope ORDER BY Scope;

-- 2. Corresponding item-fact controls, using its own status key and scope.
WITH Scopes AS (
 SELECT N'Full Dataset' AS Scope, f.* FROM dbo.FactOrderItem AS f
 UNION ALL
 SELECT N'Main Sales Scope', f.* FROM dbo.FactOrderItem AS f
 JOIN dbo.DimDeliveryStatus AS s ON s.DeliveryStatusKey=f.DeliveryStatusKey
 WHERE s.DeliveryStatus <> N'Shipping canceled'
)
SELECT Scope, COUNT_BIG(*) AS ItemRows, COUNT(DISTINCT OrderItemId) AS DistinctItems,
 COUNT(DISTINCT OrderId) AS DistinctOrders, SUM(CAST(Quantity AS BIGINT)) AS Quantity,
 SUM(SalesBeforeDiscount) AS GrossSales, SUM(DiscountAmount) AS Discount,
 SUM(SalesAfterDiscount) AS SalesValue, SUM(ProfitAmount) AS Profit
FROM Scopes GROUP BY Scope ORDER BY Scope;

-- 3. Conflicting order attributes: zero rows required before collapsing orders.
-- DISTINCT preserves NULL as a distinct value in these tuples.
WITH OrderTuples AS (
 SELECT DISTINCT [Order Id], [Customer Id], [order date (DateOrders)],
 [shipping date (DateOrders)], [Shipping Mode], [Type], [Order Status],
 [Delivery Status], [Days for shipping (real)], [Days for shipment (scheduled)],
 [Late_delivery_risk], [Market], [Order Region], [Order Country], [Order State], [Order City]
 FROM dbo.StgDataCo
)
SELECT [Order Id], COUNT_BIG(*) AS AttributeTuples
FROM OrderTuples GROUP BY [Order Id] HAVING COUNT_BIG(*) <> 1;

-- 4. Staging shipping controls by mode and overall. Execute only after check 3 is empty.
WITH Orders AS (
 SELECT DISTINCT [Order Id], [Shipping Mode], [Delivery Status], [Late_delivery_risk],
 [Days for shipping (real)], [Days for shipment (scheduled)] FROM dbo.StgDataCo
), Indicators AS (
 SELECT *, CASE WHEN [Delivery Status]=N'Shipping canceled' THEN 1 ELSE 0 END AS Canceled,
 CASE WHEN [Delivery Status]<>N'Shipping canceled' THEN 1 ELSE 0 END AS Eligible,
 CASE WHEN [Delivery Status]<>N'Shipping canceled' AND [Late_delivery_risk]=1 THEN 1 ELSE 0 END AS Late,
 CASE WHEN [Delivery Status]<>N'Shipping canceled' THEN [Days for shipping (real)] ELSE 0 END AS EligibleDays
 FROM Orders
)
SELECT CASE WHEN GROUPING([Shipping Mode])=1 THEN N'Total' ELSE [Shipping Mode] END AS ShippingMode,
 COUNT_BIG(*) AS TotalOrders, SUM(CAST(Canceled AS BIGINT)) AS CanceledOrders,
 SUM(CAST(Eligible AS BIGINT)) AS EligibleOrders, SUM(CAST(Late AS BIGINT)) AS LateOrders,
 SUM(CAST(EligibleDays AS BIGINT)) AS EligibleActualShippingDays,
 SUM(CAST([Days for shipping (real)] AS BIGINT)) AS ActualShippingDays,
 SUM(CAST([Days for shipment (scheduled)] AS BIGINT)) AS ScheduledShippingDays,
 SUM(CASE WHEN Eligible=1 AND [Days for shipping (real)] IS NULL THEN 1 ELSE 0 END) AS MissingEligibleDays,
 CAST(SUM(CAST(Late AS BIGINT)) AS DECIMAL(28,12))/NULLIF(SUM(CAST(Eligible AS BIGINT)),0) AS LateRate,
 CAST(SUM(CAST(EligibleDays AS BIGINT)) AS DECIMAL(28,12))/NULLIF(SUM(CAST(Eligible AS BIGINT)),0) AS AverageEligibleDays
FROM Indicators GROUP BY GROUPING SETS (([Shipping Mode]),()) ORDER BY ShippingMode;

-- 5. Delivery fact shipping controls. Ratios use eligible numerators and denominators.
SELECT CASE WHEN GROUPING(s.ShippingMode)=1 THEN N'Total' ELSE s.ShippingMode END AS ShippingMode,
 COUNT_BIG(*) AS FactRows, COUNT(DISTINCT f.OrderId) AS DistinctOrders,
 SUM(CAST(f.OrderCount AS BIGINT)) AS TotalOrders,
 SUM(CAST(f.CanceledOrderCount AS BIGINT)) AS CanceledOrders,
 SUM(CAST(f.EligibleOrderCount AS BIGINT)) AS EligibleOrders,
 SUM(CAST(f.LateOrderCount AS BIGINT)) AS LateOrders,
 SUM(CAST(f.EligibleActualShippingDays AS BIGINT)) AS EligibleActualShippingDays,
 SUM(CAST(f.ActualShippingDays AS BIGINT)) AS ActualShippingDays,
 SUM(CAST(f.ScheduledShippingDays AS BIGINT)) AS ScheduledShippingDays,
 CAST(SUM(CAST(f.LateOrderCount AS BIGINT)) AS DECIMAL(28,12))/NULLIF(SUM(CAST(f.EligibleOrderCount AS BIGINT)),0) AS LateRate,
 CAST(SUM(CAST(f.EligibleActualShippingDays AS BIGINT)) AS DECIMAL(28,12))/NULLIF(SUM(CAST(f.EligibleOrderCount AS BIGINT)),0) AS AverageEligibleDays
FROM dbo.FactOrderDelivery AS f
LEFT JOIN dbo.DimShippingMode AS s ON s.ShippingModeKey=f.ShippingModeKey
GROUP BY GROUPING SETS ((s.ShippingMode),()) ORDER BY ShippingMode;

-- 6. All 17 foreign-key roles: zero orphans required, including NULL keys.
WITH Keys AS (
 SELECT N'FactOrderItem' AS FactName, k.RoleName, k.DimensionName, k.KeyValue
 FROM dbo.FactOrderItem AS f CROSS APPLY (VALUES
 (N'OrderDate',N'DimDate',f.OrderDateKey),(N'ShippingDate',N'DimDate',f.ShippingDateKey),
 (N'Customer',N'DimCustomer',f.CustomerKey),(N'Product',N'DimProduct',f.ProductKey),
 (N'Destination',N'DimDestination',f.DestinationKey),(N'ShippingMode',N'DimShippingMode',f.ShippingModeKey),
 (N'TransactionType',N'DimTransactionType',f.TransactionTypeKey),
 (N'OrderStatus',N'DimOrderStatus',f.OrderStatusKey),(N'DeliveryStatus',N'DimDeliveryStatus',f.DeliveryStatusKey)
 ) AS k(RoleName,DimensionName,KeyValue)
 UNION ALL
 SELECT N'FactOrderDelivery', k.RoleName,k.DimensionName,k.KeyValue
 FROM dbo.FactOrderDelivery AS f CROSS APPLY (VALUES
 (N'OrderDate',N'DimDate',f.OrderDateKey),(N'ShippingDate',N'DimDate',f.ShippingDateKey),
 (N'Customer',N'DimCustomer',f.CustomerKey),(N'Destination',N'DimDestination',f.DestinationKey),
 (N'ShippingMode',N'DimShippingMode',f.ShippingModeKey),
 (N'TransactionType',N'DimTransactionType',f.TransactionTypeKey),
 (N'OrderStatus',N'DimOrderStatus',f.OrderStatusKey),(N'DeliveryStatus',N'DimDeliveryStatus',f.DeliveryStatusKey)
 ) AS k(RoleName,DimensionName,KeyValue)
), DimensionKeys AS (
 SELECT N'DimDate' AS DimensionName,DateKey AS KeyValue FROM dbo.DimDate
 UNION ALL SELECT N'DimCustomer',CustomerKey FROM dbo.DimCustomer
 UNION ALL SELECT N'DimProduct',ProductKey FROM dbo.DimProduct
 UNION ALL SELECT N'DimDestination',DestinationKey FROM dbo.DimDestination
 UNION ALL SELECT N'DimShippingMode',ShippingModeKey FROM dbo.DimShippingMode
 UNION ALL SELECT N'DimTransactionType',TransactionTypeKey FROM dbo.DimTransactionType
 UNION ALL SELECT N'DimOrderStatus',OrderStatusKey FROM dbo.DimOrderStatus
 UNION ALL SELECT N'DimDeliveryStatus',DeliveryStatusKey FROM dbo.DimDeliveryStatus
)
SELECT k.FactName,k.RoleName,COUNT_BIG(*) AS Orphans FROM Keys AS k
LEFT JOIN DimensionKeys AS d ON d.DimensionName=k.DimensionName AND d.KeyValue=k.KeyValue
WHERE d.KeyValue IS NULL GROUP BY k.FactName,k.RoleName;

-- 7. Business-key duplicates, including complete geographic identity: all counts zero.
WITH DuplicateGroups AS (
 SELECT N'DimDate' AS DimensionName, COUNT_BIG(*) AS N FROM dbo.DimDate GROUP BY FullDate
 UNION ALL SELECT N'DimCustomer',COUNT_BIG(*) FROM dbo.DimCustomer GROUP BY CustomerId
 UNION ALL SELECT N'DimProduct',COUNT_BIG(*) FROM dbo.DimProduct GROUP BY ProductId
 UNION ALL SELECT N'DimDestination',COUNT_BIG(*) FROM dbo.DimDestination GROUP BY Market,OrderRegion,OrderCountry,OrderState,OrderCity
 UNION ALL SELECT N'DimShippingMode',COUNT_BIG(*) FROM dbo.DimShippingMode GROUP BY ShippingMode
 UNION ALL SELECT N'DimTransactionType',COUNT_BIG(*) FROM dbo.DimTransactionType GROUP BY TransactionType
 UNION ALL SELECT N'DimOrderStatus',COUNT_BIG(*) FROM dbo.DimOrderStatus GROUP BY OrderStatus
 UNION ALL SELECT N'DimDeliveryStatus',COUNT_BIG(*) FROM dbo.DimDeliveryStatus GROUP BY DeliveryStatus
)
SELECT DimensionName,SUM(CASE WHEN N>1 THEN 1 ELSE 0 END) AS DuplicateBusinessKeyGroups
FROM DuplicateGroups GROUP BY DimensionName;

-- 8. Deployed metadata and constraint trust: source DDL alone is not runtime proof.
SELECT t.name AS TableName,c.name AS ColumnName,ty.name AS SQLType,c.max_length,c.precision,c.scale,c.is_nullable
FROM sys.tables AS t JOIN sys.columns AS c ON c.object_id=t.object_id
JOIN sys.types AS ty ON ty.user_type_id=c.user_type_id
WHERE t.name IN (N'StgDataCo',N'FactOrderItem',N'FactOrderDelivery',N'DimDate')
ORDER BY t.name,c.column_id;
SELECT name,is_disabled,is_not_trusted FROM sys.foreign_keys
WHERE parent_object_id IN (OBJECT_ID(N'dbo.FactOrderItem'),OBJECT_ID(N'dbo.FactOrderDelivery'));
SELECT name,is_disabled,is_not_trusted FROM sys.check_constraints
WHERE parent_object_id IN (OBJECT_ID(N'dbo.FactOrderItem'),OBJECT_ID(N'dbo.FactOrderDelivery'));

-- 9. Source/fact missing or additional IDs: all four differences must be empty.
SELECT [Order Item Id] AS MissingFactItem FROM dbo.StgDataCo EXCEPT SELECT OrderItemId FROM dbo.FactOrderItem;
SELECT OrderItemId AS AdditionalFactItem FROM dbo.FactOrderItem EXCEPT SELECT [Order Item Id] FROM dbo.StgDataCo;
SELECT [Order Id] AS MissingFactOrder FROM dbo.StgDataCo EXCEPT SELECT OrderId FROM dbo.FactOrderDelivery;
SELECT OrderId AS AdditionalFactOrder FROM dbo.FactOrderDelivery EXCEPT SELECT [Order Id] FROM dbo.StgDataCo;

-- 10. Date coverage and source cancellation/risk inconsistency.
SELECT COUNT_BIG(*) AS Dates,MIN(FullDate) AS FirstDate,MAX(FullDate) AS LastDate,
 DATEDIFF(DAY,MIN(FullDate),MAX(FullDate))+1 AS RequiredContinuousDays FROM dbo.DimDate;
SELECT COUNT_BIG(*) AS CanceledRowsWithLateFlag FROM dbo.StgDataCo
WHERE [Delivery Status]=N'Shipping canceled' AND [Late_delivery_risk]=1;
