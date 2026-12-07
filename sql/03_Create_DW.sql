USE DataCoDW;
GO

IF OBJECT_ID(N'dbo.DimDate', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimDate
    (
        DateKey INT NOT NULL,
        FullDate DATE NOT NULL,
        CalendarYear SMALLINT NOT NULL,
        CalendarQuarter TINYINT NOT NULL,
        CalendarMonth TINYINT NOT NULL,
        DayOfMonth TINYINT NOT NULL,

        CONSTRAINT PK_DimDate
            PRIMARY KEY (DateKey),

        CONSTRAINT UQ_DimDate_FullDate
            UNIQUE (FullDate)
    );
END;
GO

SELECT *
FROM dbo.DimDate;

USE DataCoDW;
GO

IF OBJECT_ID(N'dbo.DimCustomer', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimCustomer
    (
        CustomerKey INT IDENTITY(1,1) NOT NULL,
        CustomerId INT NOT NULL,
        CustomerSegment NVARCHAR(100) NULL,
        CustomerCity NVARCHAR(100) NULL,
        CustomerState NVARCHAR(100) NULL,
        CustomerCountry NVARCHAR(100) NULL,

        CONSTRAINT PK_DimCustomer
            PRIMARY KEY (CustomerKey),

        CONSTRAINT UQ_DimCustomer_CustomerId
            UNIQUE (CustomerId)
    );
END;
GO

USE DataCoDW;
GO

IF OBJECT_ID(N'dbo.DimProduct', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimProduct
    (
        ProductKey INT IDENTITY(1,1) NOT NULL,
        ProductId INT NOT NULL,
        ProductName NVARCHAR(100) NULL,
        CategoryId INT NULL,
        CategoryName NVARCHAR(100) NULL,
        DepartmentId INT NULL,
        DepartmentName NVARCHAR(100) NULL,

        CONSTRAINT PK_DimProduct
            PRIMARY KEY (ProductKey),

        CONSTRAINT UQ_DimProduct_ProductId
            UNIQUE (ProductId)
    );
END;
GO

USE DataCoDW;
GO

IF OBJECT_ID(N'dbo.DimDestination', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimDestination
    (
        DestinationKey INT IDENTITY(1,1) NOT NULL,
        Market NVARCHAR(100) NOT NULL,
        OrderRegion NVARCHAR(100) NOT NULL,
        OrderCountry NVARCHAR(100) NOT NULL,
        OrderState NVARCHAR(100) NOT NULL,
        OrderCity NVARCHAR(100) NOT NULL,

        CONSTRAINT PK_DimDestination
            PRIMARY KEY (DestinationKey),

        CONSTRAINT UQ_DimDestination_Location
            UNIQUE NONCLUSTERED
            (
                Market,
                OrderRegion,
                OrderCountry,
                OrderState,
                OrderCity
            )
    );
END;
GO

USE DataCoDW;
GO

IF OBJECT_ID(N'dbo.DimShippingMode', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimShippingMode
    (
        ShippingModeKey INT IDENTITY(1,1) NOT NULL,
        ShippingMode NVARCHAR(100) NOT NULL,

        CONSTRAINT PK_DimShippingMode
            PRIMARY KEY (ShippingModeKey),

        CONSTRAINT UQ_DimShippingMode_Name
            UNIQUE (ShippingMode)
    );
END;
GO

IF OBJECT_ID(N'dbo.DimTransactionType', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimTransactionType
    (
        TransactionTypeKey INT IDENTITY(1,1) NOT NULL,
        TransactionType NVARCHAR(100) NOT NULL,

        CONSTRAINT PK_DimTransactionType
            PRIMARY KEY (TransactionTypeKey),

        CONSTRAINT UQ_DimTransactionType_Name
            UNIQUE (TransactionType)
    );
END;
GO

IF OBJECT_ID(N'dbo.DimOrderStatus', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimOrderStatus
    (
        OrderStatusKey INT IDENTITY(1,1) NOT NULL,
        OrderStatus NVARCHAR(100) NOT NULL,

        CONSTRAINT PK_DimOrderStatus
            PRIMARY KEY (OrderStatusKey),

        CONSTRAINT UQ_DimOrderStatus_Name
            UNIQUE (OrderStatus)
    );
END;
GO

IF OBJECT_ID(N'dbo.DimDeliveryStatus', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimDeliveryStatus
    (
        DeliveryStatusKey INT IDENTITY(1,1) NOT NULL,
        DeliveryStatus NVARCHAR(100) NOT NULL,

        CONSTRAINT PK_DimDeliveryStatus
            PRIMARY KEY (DeliveryStatusKey),

        CONSTRAINT UQ_DimDeliveryStatus_Name
            UNIQUE (DeliveryStatus)
    );
END;
GO

USE DataCoDW;
GO

IF OBJECT_ID(N'dbo.FactOrderItem', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.FactOrderItem
    (
        OrderItemId INT NOT NULL,
        OrderId INT NOT NULL,

        OrderDateKey INT NOT NULL,
        ShippingDateKey INT NOT NULL,
        CustomerKey INT NOT NULL,
        ProductKey INT NOT NULL,
        DestinationKey INT NOT NULL,
        ShippingModeKey INT NOT NULL,
        TransactionTypeKey INT NOT NULL,
        OrderStatusKey INT NOT NULL,
        DeliveryStatusKey INT NOT NULL,

        Quantity INT NOT NULL,
        SalesBeforeDiscount DECIMAL(19,9) NOT NULL,
        DiscountAmount DECIMAL(19,9) NOT NULL,
        SalesAfterDiscount DECIMAL(19,9) NOT NULL,
        ProfitAmount DECIMAL(19,9) NOT NULL,

        LineCount TINYINT NOT NULL
            CONSTRAINT DF_FactOrderItem_LineCount DEFAULT (1),

        CONSTRAINT PK_FactOrderItem
            PRIMARY KEY (OrderItemId),

        CONSTRAINT CK_FactOrderItem_LineCount
            CHECK (LineCount = 1),

        CONSTRAINT FK_FactOrderItem_OrderDate
            FOREIGN KEY (OrderDateKey)
            REFERENCES dbo.DimDate (DateKey),

        CONSTRAINT FK_FactOrderItem_ShippingDate
            FOREIGN KEY (ShippingDateKey)
            REFERENCES dbo.DimDate (DateKey),

        CONSTRAINT FK_FactOrderItem_Customer
            FOREIGN KEY (CustomerKey)
            REFERENCES dbo.DimCustomer (CustomerKey),

        CONSTRAINT FK_FactOrderItem_Product
            FOREIGN KEY (ProductKey)
            REFERENCES dbo.DimProduct (ProductKey),

        CONSTRAINT FK_FactOrderItem_Destination
            FOREIGN KEY (DestinationKey)
            REFERENCES dbo.DimDestination (DestinationKey),

        CONSTRAINT FK_FactOrderItem_ShippingMode
            FOREIGN KEY (ShippingModeKey)
            REFERENCES dbo.DimShippingMode (ShippingModeKey),

        CONSTRAINT FK_FactOrderItem_TransactionType
            FOREIGN KEY (TransactionTypeKey)
            REFERENCES dbo.DimTransactionType (TransactionTypeKey),

        CONSTRAINT FK_FactOrderItem_OrderStatus
            FOREIGN KEY (OrderStatusKey)
            REFERENCES dbo.DimOrderStatus (OrderStatusKey),

        CONSTRAINT FK_FactOrderItem_DeliveryStatus
            FOREIGN KEY (DeliveryStatusKey)
            REFERENCES dbo.DimDeliveryStatus (DeliveryStatusKey)
    );
END;
GO

SELECT COUNT(*) AS TotalOrderItems
FROM dbo.FactOrderItem;

USE DataCoDW;
GO

IF OBJECT_ID(N'dbo.FactOrderDelivery', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.FactOrderDelivery
    (
        OrderId INT NOT NULL,

        OrderDateKey INT NOT NULL,
        ShippingDateKey INT NOT NULL,
        CustomerKey INT NOT NULL,
        DestinationKey INT NOT NULL,
        ShippingModeKey INT NOT NULL,
        TransactionTypeKey INT NOT NULL,
        OrderStatusKey INT NOT NULL,
        DeliveryStatusKey INT NOT NULL,

        ActualShippingDays INT NOT NULL,
        ScheduledShippingDays INT NOT NULL,

        OrderCount TINYINT NOT NULL,
        LateOrderCount TINYINT NOT NULL,
        CanceledOrderCount TINYINT NOT NULL,
        EligibleOrderCount TINYINT NOT NULL,
        EligibleActualShippingDays INT NOT NULL,

        CONSTRAINT PK_FactOrderDelivery
            PRIMARY KEY (OrderId),

        CONSTRAINT CK_FactOrderDelivery_OrderCount
            CHECK (OrderCount = 1),

        CONSTRAINT CK_FactOrderDelivery_Flags
            CHECK
            (
                LateOrderCount IN (0, 1)
                AND CanceledOrderCount IN (0, 1)
                AND EligibleOrderCount IN (0, 1)
                AND CanceledOrderCount + EligibleOrderCount = 1
                AND LateOrderCount <= EligibleOrderCount
            ),

        CONSTRAINT CK_FactOrderDelivery_EligibleDays
            CHECK
            (
                EligibleActualShippingDays =
                    CASE WHEN EligibleOrderCount = 1
                        THEN ActualShippingDays
                        ELSE 0
                    END
            ),

        CONSTRAINT FK_FactOrderDelivery_OrderDate
            FOREIGN KEY (OrderDateKey)
            REFERENCES dbo.DimDate (DateKey),

        CONSTRAINT FK_FactOrderDelivery_ShippingDate
            FOREIGN KEY (ShippingDateKey)
            REFERENCES dbo.DimDate (DateKey),

        CONSTRAINT FK_FactOrderDelivery_Customer
            FOREIGN KEY (CustomerKey)
            REFERENCES dbo.DimCustomer (CustomerKey),

        CONSTRAINT FK_FactOrderDelivery_Destination
            FOREIGN KEY (DestinationKey)
            REFERENCES dbo.DimDestination (DestinationKey),

        CONSTRAINT FK_FactOrderDelivery_ShippingMode
            FOREIGN KEY (ShippingModeKey)
            REFERENCES dbo.DimShippingMode (ShippingModeKey),

        CONSTRAINT FK_FactOrderDelivery_TransactionType
            FOREIGN KEY (TransactionTypeKey)
            REFERENCES dbo.DimTransactionType (TransactionTypeKey),

        CONSTRAINT FK_FactOrderDelivery_OrderStatus
            FOREIGN KEY (OrderStatusKey)
            REFERENCES dbo.DimOrderStatus (OrderStatusKey),

        CONSTRAINT FK_FactOrderDelivery_DeliveryStatus
            FOREIGN KEY (DeliveryStatusKey)
            REFERENCES dbo.DimDeliveryStatus (DeliveryStatusKey)
    );
END;
GO

SELECT COUNT(*) AS TotalOrders
FROM dbo.FactOrderDelivery;