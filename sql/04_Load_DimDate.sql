DECLARE @StartDate DATE;
DECLARE @EndDate DATE;

-- Determine the date range from order and shipping dates
SELECT
    @StartDate = MIN(d.FullDate),
    @EndDate = MAX(d.FullDate)
FROM dbo.StgDataCo AS s
CROSS APPLY
(
    VALUES
        (CAST(s.[order date (DateOrders)] AS DATE)),
        (CAST(s.[shipping date (DateOrders)] AS DATE))
) AS d(FullDate);

IF @StartDate IS NULL OR @EndDate IS NULL
BEGIN
    THROW 51000, 'Staging contains no valid dates.', 1;
END;

-- Generate every calendar date within the source range
;WITH DateSeries AS
(
    SELECT @StartDate AS FullDate

    UNION ALL

    SELECT DATEADD(DAY, 1, FullDate)
    FROM DateSeries
    WHERE FullDate < @EndDate
)
INSERT INTO dbo.DimDate
(
    DateKey,
    FullDate,
    CalendarYear,
    CalendarQuarter,
    CalendarMonth,
    DayOfMonth
)
SELECT
    YEAR(d.FullDate) * 10000
        + MONTH(d.FullDate) * 100
        + DAY(d.FullDate),
    d.FullDate,
    YEAR(d.FullDate),
    DATEPART(QUARTER, d.FullDate),
    MONTH(d.FullDate),
    DAY(d.FullDate)
FROM DateSeries AS d
WHERE NOT EXISTS
(
    SELECT 1
    FROM dbo.DimDate AS existing
    WHERE existing.FullDate = d.FullDate
)
OPTION (MAXRECURSION 0);