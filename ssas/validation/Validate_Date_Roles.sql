SELECT
    COUNT(CASE WHEN OrderDateKey >= 20180201 AND OrderDateKey < 20180301
               THEN 1 END) AS OrdersPlaced,
    COUNT(CASE WHEN ShippingDateKey >= 20180201 AND ShippingDateKey < 20180301
               THEN 1 END) AS OrdersShipped
FROM DataCoDW.dbo.FactOrderDelivery;