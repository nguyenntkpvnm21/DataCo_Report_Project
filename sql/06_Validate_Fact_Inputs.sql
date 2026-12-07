USE DataCoDW;
GO

-- Validate dimension key coverage before loading facts
SELECT
    COUNT(*) AS JoinedRows,

    SUM(CASE WHEN orderDate.DateKey IS NULL
        THEN 1 ELSE 0 END) AS MissingOrderDateKeys,

    SUM(CASE WHEN shippingDate.DateKey IS NULL
        THEN 1 ELSE 0 END) AS MissingShippingDateKeys,

    SUM(CASE WHEN customer.CustomerKey IS NULL
        THEN 1 ELSE 0 END) AS MissingCustomerKeys,

    SUM(CASE WHEN product.ProductKey IS NULL
        THEN 1 ELSE 0 END) AS MissingProductKeys,

    SUM(CASE WHEN destination.DestinationKey IS NULL
        THEN 1 ELSE 0 END) AS MissingDestinationKeys,

    SUM(CASE WHEN shippingMode.ShippingModeKey IS NULL
        THEN 1 ELSE 0 END) AS MissingShippingModeKeys,

    SUM(CASE WHEN transactionType.TransactionTypeKey IS NULL
        THEN 1 ELSE 0 END) AS MissingTransactionTypeKeys,

    SUM(CASE WHEN orderStatus.OrderStatusKey IS NULL
        THEN 1 ELSE 0 END) AS MissingOrderStatusKeys,

    SUM(CASE WHEN deliveryStatus.DeliveryStatusKey IS NULL
        THEN 1 ELSE 0 END) AS MissingDeliveryStatusKeys

FROM dbo.StgDataCo AS staging

LEFT JOIN dbo.DimDate AS orderDate
    ON orderDate.FullDate =
        CAST(staging.[order date (DateOrders)] AS DATE)

LEFT JOIN dbo.DimDate AS shippingDate
    ON shippingDate.FullDate =
        CAST(staging.[shipping date (DateOrders)] AS DATE)

LEFT JOIN dbo.DimCustomer AS customer
    ON customer.CustomerId = staging.[Customer Id]

LEFT JOIN dbo.DimProduct AS product
    ON product.ProductId = staging.[Product Card Id]

LEFT JOIN dbo.DimDestination AS destination
    ON destination.Market = staging.[Market]
    AND destination.OrderRegion = staging.[Order Region]
    AND destination.OrderCountry = staging.[Order Country]
    AND destination.OrderState = staging.[Order State]
    AND destination.OrderCity = staging.[Order City]

LEFT JOIN dbo.DimShippingMode AS shippingMode
    ON shippingMode.ShippingMode = staging.[Shipping Mode]

LEFT JOIN dbo.DimTransactionType AS transactionType
    ON transactionType.TransactionType = staging.[Type]

LEFT JOIN dbo.DimOrderStatus AS orderStatus
    ON orderStatus.OrderStatus = staging.[Order Status]

LEFT JOIN dbo.DimDeliveryStatus AS deliveryStatus
    ON deliveryStatus.DeliveryStatus = staging.[Delivery Status];