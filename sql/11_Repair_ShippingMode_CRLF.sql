-- One-time repair, safe to repeat. Run against DataCoDW before the corrected ETL.
-- Only terminal CR/LF is removed. Surrogate keys and both fact FK values stay intact.
SET NOCOUNT ON;
SET XACT_ABORT ON;
IF DB_NAME() <> N'DataCoDW' THROW 51000, 'Connect explicitly to DataCoDW.', 1;
IF @@TRANCOUNT <> 0 THROW 51004, 'Run this repair outside an existing transaction.', 1;

BEGIN TRY
    BEGIN TRANSACTION;
    DECLARE @Modes TABLE (ShippingModeKey INT PRIMARY KEY, BeforeLabel NVARCHAR(100), AfterLabel NVARCHAR(100));
    INSERT @Modes
    SELECT ShippingModeKey, ShippingMode, ShippingMode
    FROM dbo.DimShippingMode WITH (UPDLOCK, HOLDLOCK);
    IF (SELECT COUNT(*) FROM @Modes) <> 4
        THROW 51001, 'Expected exactly four existing ShippingMode members; no repair applied.', 1;

    WHILE EXISTS (SELECT 1 FROM @Modes WHERE UNICODE(RIGHT(AfterLabel, 1)) IN (10, 13))
        UPDATE @Modes SET AfterLabel = LEFT(AfterLabel, LEN(AfterLabel) - 1)
        WHERE UNICODE(RIGHT(AfterLabel, 1)) IN (10, 13);

    DECLARE @Expected TABLE (Label NVARCHAR(100) NOT NULL);
    INSERT @Expected VALUES (N'First Class'), (N'Same Day'), (N'Second Class'), (N'Standard Class');
    -- Binary comparisons include terminal spaces and every hidden character.
    IF EXISTS (SELECT CONVERT(VARBINARY(200), AfterLabel) FROM @Modes
               EXCEPT SELECT CONVERT(VARBINARY(200), Label) FROM @Expected)
       OR EXISTS (SELECT CONVERT(VARBINARY(200), Label) FROM @Expected
                  EXCEPT SELECT CONVERT(VARBINARY(200), AfterLabel) FROM @Modes)
       OR EXISTS (SELECT CONVERT(VARBINARY(200), AfterLabel) FROM @Modes
                  GROUP BY CONVERT(VARBINARY(200), AfterLabel) HAVING COUNT(*) > 1)
        THROW 51002, 'Normalized labels are not exactly the four approved unique labels.', 1;

    -- Temporary tables provide cardinality statistics for the full-size EXCEPT checks.
    CREATE TABLE #ItemFK (OrderItemId INT PRIMARY KEY, ShippingModeKey INT NOT NULL);
    CREATE TABLE #OrderFK (OrderId INT PRIMARY KEY, ShippingModeKey INT NOT NULL);
    INSERT #ItemFK SELECT OrderItemId, ShippingModeKey FROM dbo.FactOrderItem WITH (HOLDLOCK);
    INSERT #OrderFK SELECT OrderId, ShippingModeKey FROM dbo.FactOrderDelivery WITH (HOLDLOCK);

    UPDATE d SET ShippingMode = m.AfterLabel
    FROM dbo.DimShippingMode d JOIN @Modes m ON m.ShippingModeKey = d.ShippingModeKey
    WHERE CONVERT(VARBINARY(200), m.BeforeLabel) <> CONVERT(VARBINARY(200), m.AfterLabel);
    DECLARE @Changed INT = @@ROWCOUNT;

    IF EXISTS (SELECT ShippingModeKey, CONVERT(VARBINARY(200), AfterLabel) FROM @Modes
               EXCEPT SELECT ShippingModeKey, CONVERT(VARBINARY(200), ShippingMode) FROM dbo.DimShippingMode)
       OR (SELECT COUNT(*) FROM dbo.DimShippingMode) <> 4
       OR EXISTS (SELECT OrderItemId, ShippingModeKey FROM #ItemFK
                  EXCEPT SELECT OrderItemId, ShippingModeKey FROM dbo.FactOrderItem)
       OR EXISTS (SELECT OrderItemId, ShippingModeKey FROM dbo.FactOrderItem
                  EXCEPT SELECT OrderItemId, ShippingModeKey FROM #ItemFK)
       OR EXISTS (SELECT OrderId, ShippingModeKey FROM #OrderFK
                  EXCEPT SELECT OrderId, ShippingModeKey FROM dbo.FactOrderDelivery)
       OR EXISTS (SELECT OrderId, ShippingModeKey FROM dbo.FactOrderDelivery
                  EXCEPT SELECT OrderId, ShippingModeKey FROM #OrderFK)
        THROW 51003, 'Post-check failed: dimension identity or fact references changed.', 1;

    SELECT ShippingModeKey, BeforeLabel, AfterLabel,
           CONVERT(VARCHAR(400), CONVERT(VARBINARY(200), BeforeLabel), 2) AS BeforeUTF16Hex,
           CONVERT(VARCHAR(400), CONVERT(VARBINARY(200), AfterLabel), 2) AS AfterUTF16Hex
    FROM @Modes ORDER BY ShippingModeKey;
    DROP TABLE #ItemFK;
    DROP TABLE #OrderFK;
    COMMIT TRANSACTION;
    SELECT @Changed AS RepairedMembers, N'COMMITTED; keys and fact references preserved' AS Result;
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH;
