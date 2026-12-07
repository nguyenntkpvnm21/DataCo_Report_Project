SELECT DISTINCT
    staging.[Order Id] AS OrderId,

    orderDate.DateKey AS OrderDateKey,
    shippingDate.DateKey AS ShippingDateKey,
    customer.CustomerKey,
    destination.DestinationKey,
    shippingMode.ShippingModeKey,
    transactionType.TransactionTypeKey,
    orderStatus.OrderStatusKey,
    deliveryStatus.DeliveryStatusKey,

    staging.[Days for shipping (real)] AS ActualShippingDays,
    staging.[Days for shipment (scheduled)] AS ScheduledShippingDays,

    CAST(1 AS TINYINT) AS OrderCount,

    CAST(
        CASE WHEN staging.[Late_delivery_risk] = 1
            THEN 1 ELSE 0
        END AS TINYINT
    ) AS LateOrderCount,

    CAST(
        CASE WHEN staging.[Delivery Status] = N'Shipping canceled'
            THEN 1 ELSE 0
        END AS TINYINT
    ) AS CanceledOrderCount,

    CAST(
        CASE WHEN staging.[Delivery Status] = N'Shipping canceled'
            THEN 0 ELSE 1
        END AS TINYINT
    ) AS EligibleOrderCount,

    CASE WHEN staging.[Delivery Status] = N'Shipping canceled'
        THEN 0
        ELSE staging.[Days for shipping (real)]
    END AS EligibleActualShippingDays

FROM dbo.StgDataCo AS staging

LEFT JOIN dbo.DimDate AS orderDate
    ON orderDate.FullDate =
        CAST(staging.[order date (DateOrders)] AS DATE)

LEFT JOIN dbo.DimDate AS shippingDate
    ON shippingDate.FullDate =
        CAST(staging.[shipping date (DateOrders)] AS DATE)

LEFT JOIN dbo.DimCustomer AS customer
    ON customer.CustomerId = staging.[Customer Id]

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