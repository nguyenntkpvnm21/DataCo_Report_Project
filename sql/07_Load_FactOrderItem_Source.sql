SELECT
    staging.[Order Item Id] AS OrderItemId,
    staging.[Order Id] AS OrderId,

    orderDate.DateKey AS OrderDateKey,
    shippingDate.DateKey AS ShippingDateKey,
    customer.CustomerKey,
    product.ProductKey,
    destination.DestinationKey,
    shippingMode.ShippingModeKey,
    transactionType.TransactionTypeKey,
    orderStatus.OrderStatusKey,
    deliveryStatus.DeliveryStatusKey,

    staging.[Order Item Quantity] AS Quantity,
    staging.[Sales] AS SalesBeforeDiscount,
    staging.[Order Item Discount] AS DiscountAmount,
    staging.[Order Item Total] AS SalesAfterDiscount,
    staging.[Order Profit Per Order] AS ProfitAmount,

    CAST(1 AS TINYINT) AS LineCount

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