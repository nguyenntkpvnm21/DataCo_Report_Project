USE DataCoDW;
GO

-- Validate fact grain and line-count measures
SELECT
    COUNT(*) AS TotalRows,
    COUNT(DISTINCT OrderItemId) AS DistinctOrderItems,
    COUNT(DISTINCT OrderId) AS DistinctOrders,
    SUM(CAST(LineCount AS BIGINT)) AS TotalLineCount,
    SUM(CASE WHEN ProfitAmount < 0 THEN 1 ELSE 0 END)
        AS NegativeProfitRows
FROM dbo.FactOrderItem;

-- Reconcile quantities and financial totals with staging
SELECT
    N'Staging' AS Dataset,
    SUM([Order Item Quantity]) AS TotalQuantity,
    SUM([Sales]) AS TotalSalesBeforeDiscount,
    SUM([Order Item Discount]) AS TotalDiscount,
    SUM([Order Item Total]) AS TotalSalesAfterDiscount,
    SUM([Order Profit Per Order]) AS TotalProfit
FROM dbo.StgDataCo

UNION ALL

SELECT
    N'FactOrderItem',
    SUM(Quantity),
    SUM(SalesBeforeDiscount),
    SUM(DiscountAmount),
    SUM(SalesAfterDiscount),
    SUM(ProfitAmount)
FROM dbo.FactOrderItem;

USE DataCoDW;
GO

-- Validate order grain and delivery counts
SELECT
    COUNT(*) AS TotalRows,
    COUNT(DISTINCT OrderId) AS DistinctOrders,
    SUM(OrderCount) AS TotalOrderCount,
    SUM(LateOrderCount) AS LateOrders,
    SUM(CanceledOrderCount) AS CanceledOrders,
    SUM(EligibleOrderCount) AS EligibleOrders
FROM dbo.FactOrderDelivery;

-- Calculate the late delivery rate among eligible orders
SELECT
    CAST(
        100.0 * SUM(LateOrderCount)
        / NULLIF(SUM(EligibleOrderCount), 0)
        AS DECIMAL(6,2)
    ) AS LateDeliveryRatePct
FROM dbo.FactOrderDelivery;

-- Reconcile shipping-day totals at order level
;WITH SourceOrders AS
(
    SELECT DISTINCT
        [Order Id],
        [Days for shipping (real)],
        [Days for shipment (scheduled)],
        [Delivery Status]
    FROM dbo.StgDataCo
)
SELECT
    N'Staging' AS Dataset,
    COUNT(*) AS TotalOrders,
    SUM([Days for shipping (real)]) AS TotalActualShippingDays,
    SUM([Days for shipment (scheduled)]) AS TotalScheduledShippingDays,
    SUM(
        CASE WHEN [Delivery Status] = N'Shipping canceled'
            THEN 0
            ELSE [Days for shipping (real)]
        END
    ) AS TotalEligibleActualShippingDays
FROM SourceOrders

UNION ALL

SELECT
    N'FactOrderDelivery',
    COUNT(*),
    SUM(ActualShippingDays),
    SUM(ScheduledShippingDays),
    SUM(EligibleActualShippingDays)
FROM dbo.FactOrderDelivery;