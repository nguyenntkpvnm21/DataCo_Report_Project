USE DataCoDW;
GO

SELECT
    COUNT(*) AS TotalDates,
    MIN(FullDate) AS FirstDate,
    MAX(FullDate) AS LastDate,
    COUNT(DISTINCT DateKey) AS DistinctDateKeys
FROM dbo.DimDate;

SELECT TOP (5) *
FROM dbo.DimDate
ORDER BY FullDate;

USE DataCoDW;
GO

SELECT
    COUNT(*) AS TotalCustomers,
    COUNT(DISTINCT CustomerId) AS DistinctCustomerIds
FROM dbo.DimCustomer;

USE DataCoDW;
GO

-- Validate product count and hierarchy coverage
SELECT
    COUNT(*) AS TotalProducts,
    COUNT(DISTINCT ProductId) AS DistinctProductIds,
    COUNT(DISTINCT CategoryId) AS DistinctCategories,
    COUNT(DISTINCT DepartmentId) AS DistinctDepartments
FROM dbo.DimProduct;

USE DataCoDW;
GO

-- Reconcile destination coverage with staging
;WITH SourceDestinations AS
(
    SELECT DISTINCT
        [Market] AS Market,
        [Order Region] AS OrderRegion,
        [Order Country] AS OrderCountry,
        [Order State] AS OrderState,
        [Order City] AS OrderCity
    FROM dbo.StgDataCo
)
SELECT
    (SELECT COUNT(*) FROM SourceDestinations)
        AS SourceDestinations,

    (SELECT COUNT(*) FROM dbo.DimDestination)
        AS WarehouseDestinations,

    COUNT(*) AS MissingDestinations
FROM SourceDestinations AS source
WHERE NOT EXISTS
(
    SELECT 1
    FROM dbo.DimDestination AS destination
    WHERE destination.Market = source.Market
      AND destination.OrderRegion = source.OrderRegion
      AND destination.OrderCountry = source.OrderCountry
      AND destination.OrderState = source.OrderState
      AND destination.OrderCity = source.OrderCity
);

-- Validate geographic coverage
SELECT
    COUNT(DISTINCT Market) AS DistinctMarkets,
    COUNT(DISTINCT OrderRegion) AS DistinctRegions,
    COUNT(DISTINCT OrderCountry) AS DistinctCountries
FROM dbo.DimDestination;

USE DataCoDW;
GO

-- Reconcile dimension counts with staging
SELECT
    N'DimShippingMode' AS DimensionName,
    COUNT(DISTINCT [Shipping Mode]) AS SourceValues,
    (SELECT COUNT(*) FROM dbo.DimShippingMode) AS WarehouseRows
FROM dbo.StgDataCo

UNION ALL

SELECT
    N'DimTransactionType',
    COUNT(DISTINCT [Type]),
    (SELECT COUNT(*) FROM dbo.DimTransactionType)
FROM dbo.StgDataCo

UNION ALL

SELECT
    N'DimOrderStatus',
    COUNT(DISTINCT [Order Status]),
    (SELECT COUNT(*) FROM dbo.DimOrderStatus)
FROM dbo.StgDataCo

UNION ALL

SELECT
    N'DimDeliveryStatus',
    COUNT(DISTINCT [Delivery Status]),
    (SELECT COUNT(*) FROM dbo.DimDeliveryStatus)
FROM dbo.StgDataCo;