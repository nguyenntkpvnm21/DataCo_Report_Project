USE DataCoDW;
GO

IF OBJECT_ID(N'dbo.StgDataCo', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.StgDataCo
    (
        [Order Item Id] INT NOT NULL,
        [Order Id] INT NOT NULL,

        [Customer Id] INT NOT NULL,
        [Customer Segment] NVARCHAR(100) NULL,
        [Customer City] NVARCHAR(100) NULL,
        [Customer State] NVARCHAR(100) NULL,
        [Customer Country] NVARCHAR(100) NULL,

        [Product Card Id] INT NOT NULL,
        [Product Name] NVARCHAR(100) NULL,
        [Category Id] INT NULL,
        [Category Name] NVARCHAR(100) NULL,
        [Department Id] INT NULL,
        [Department Name] NVARCHAR(100) NULL,

        [order date (DateOrders)] DATETIME2(0) NULL,
        [shipping date (DateOrders)] DATETIME2(0) NULL,

        [Market] NVARCHAR(100) NULL,
        [Order Region] NVARCHAR(100) NULL,
        [Order Country] NVARCHAR(100) NULL,
        [Order State] NVARCHAR(100) NULL,
        [Order City] NVARCHAR(100) NULL,

        [Shipping Mode] NVARCHAR(100) NULL,
        [Type] NVARCHAR(100) NULL,
        [Order Status] NVARCHAR(100) NULL,
        [Delivery Status] NVARCHAR(100) NULL,

        [Days for shipping (real)] INT NULL,
        [Days for shipment (scheduled)] INT NULL,
        [Late_delivery_risk] BIT NULL,

        [Order Item Quantity] INT NULL,
        [Sales] DECIMAL(19,9) NULL,
        [Order Item Discount] DECIMAL(19,9) NULL,
        [Order Item Total] DECIMAL(19,9) NULL,
        [Order Profit Per Order] DECIMAL(19,9) NULL,

        CONSTRAINT PK_StgDataCo
            PRIMARY KEY ([Order Item Id])
    );
END;
GO

SELECT COUNT(*) AS TotalRows
FROM dbo.StgDataCo;