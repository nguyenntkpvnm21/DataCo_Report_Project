USE DataCoDW;
GO

-- 1. Validate row count and unique identifiers
SELECT
    COUNT(*) AS TotalRows,
    COUNT(DISTINCT [Order Item Id]) AS DistinctOrderItems,
    COUNT(DISTINCT [Order Id]) AS DistinctOrders
FROM dbo.StgDataCo;

-- 2. Reconcile financial totals with the cleaned CSV
SELECT
    SUM([Sales]) AS TotalSales,
    SUM([Order Item Discount]) AS TotalDiscount,
    SUM([Order Item Total]) AS TotalAfterDiscount,
    SUM([Order Profit Per Order]) AS TotalProfit
FROM dbo.StgDataCo;

-- 3. Check late orders, shipping cancellations, and negative-profit rows
SELECT
    COUNT(DISTINCT CASE
        WHEN [Late_delivery_risk] = 1
        THEN [Order Id]
    END) AS LateOrders,

    COUNT(DISTINCT CASE
        WHEN [Delivery Status] = N'Shipping canceled'
        THEN [Order Id]
    END) AS ShippingCanceledOrders,

    SUM(CASE
        WHEN [Order Profit Per Order] < 0 THEN 1
        ELSE 0
    END) AS NegativeProfitRows
FROM dbo.StgDataCo;