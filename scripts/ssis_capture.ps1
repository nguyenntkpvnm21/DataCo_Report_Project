param(
    [Parameter(Mandatory=$true)][string]$Label,
    [string]$Server = '.',
    [string]$Database = 'DataCoDW',
    [string]$HashQueryFile = ''
)
# Read-only capture. Decimal values remain strings; hidden characters are JSON escaped.
$ErrorActionPreference = 'Stop'
$biRoot = Split-Path $PSScriptRoot -Parent
$biOut = Join-Path $biRoot 'reports/validation/ssis_acceptance'
New-Item -ItemType Directory -Path $biOut -Force | Out-Null
$biConnection = New-Object System.Data.SqlClient.SqlConnection("Server=$Server;Database=$Database;Integrated Security=True;Connect Timeout=10;Application Name=DataCo SSIS acceptance")
$biConnection.Open()
try {
    $biSql = Get-Content (Join-Path $biRoot 'sql/10_Chau_Validation_ReadOnly.sql') -Raw
    $biSql += @'

SELECT ShippingModeKey, ShippingMode,
 CONVERT(VARCHAR(400),CONVERT(VARBINARY(200),ShippingMode),2) AS LabelUTF16Hex,
 DATALENGTH(ShippingMode) AS LabelBytes,UNICODE(RIGHT(ShippingMode,1)) AS LastCodePoint
FROM dbo.DimShippingMode ORDER BY ShippingModeKey;
SELECT [Shipping Mode] AS ShippingMode,COUNT_BIG(*) AS ItemRows,
 CONVERT(VARCHAR(400),CONVERT(VARBINARY(200),[Shipping Mode]),2) AS LabelUTF16Hex
FROM dbo.StgDataCo GROUP BY [Shipping Mode];
SELECT N'Staging' AS Scope,COUNT_BIG(*) AS AffectedRows FROM dbo.StgDataCo
WHERE CHARINDEX(NCHAR(13),[Shipping Mode])>0 OR CHARINDEX(NCHAR(10),[Shipping Mode])>0
 OR DATALENGTH([Shipping Mode])<>DATALENGTH(LTRIM(RTRIM([Shipping Mode])))
UNION ALL SELECT N'Dimension',COUNT_BIG(*) FROM dbo.DimShippingMode
WHERE CHARINDEX(NCHAR(13),ShippingMode)>0 OR CHARINDEX(NCHAR(10),ShippingMode)>0
 OR DATALENGTH(ShippingMode)<>DATALENGTH(LTRIM(RTRIM(ShippingMode)));
SELECT N'First Class exact label' AS LabelFilter,COUNT_BIG(*) AS Matches
FROM dbo.StgDataCo WHERE CONVERT(VARBINARY(200),[Shipping Mode])=CONVERT(VARBINARY(200),N'First Class');
SELECT COUNT_BIG(*) AS NegativeProfitRows FROM dbo.FactOrderItem WHERE ProfitAmount<0;
SELECT N'DimDate' AS Dimension, COUNT_BIG(*) AS Rows FROM dbo.DimDate
UNION ALL SELECT N'DimCustomer',COUNT_BIG(*) FROM dbo.DimCustomer
UNION ALL SELECT N'DimProduct',COUNT_BIG(*) FROM dbo.DimProduct
UNION ALL SELECT N'DimDestination',COUNT_BIG(*) FROM dbo.DimDestination
UNION ALL SELECT N'DimShippingMode',COUNT_BIG(*) FROM dbo.DimShippingMode
UNION ALL SELECT N'DimTransactionType',COUNT_BIG(*) FROM dbo.DimTransactionType
UNION ALL SELECT N'DimOrderStatus',COUNT_BIG(*) FROM dbo.DimOrderStatus
UNION ALL SELECT N'DimDeliveryStatus',COUNT_BIG(*) FROM dbo.DimDeliveryStatus;
'@
    foreach ($biSpec in @(@('07_Load_FactOrderItem_Source.sql','FactOrderItem'),@('09_Load_FactOrderDelivery_Source.sql','FactOrderDelivery'))) {
        $biSource = (Get-Content (Join-Path $biRoot ('sql/'+$biSpec[0])) -Raw).Trim().TrimEnd(';')
        $biTable = $biSpec[1]
        # Source SELECT column order equals the physical fact schema; explicit names protect this contract.
        $biFields = if ($biTable -eq 'FactOrderItem') {'OrderItemId,OrderId,OrderDateKey,ShippingDateKey,CustomerKey,ProductKey,DestinationKey,ShippingModeKey,TransactionTypeKey,OrderStatusKey,DeliveryStatusKey,Quantity,SalesBeforeDiscount,DiscountAmount,SalesAfterDiscount,ProfitAmount,LineCount'} else {'OrderId,OrderDateKey,ShippingDateKey,CustomerKey,DestinationKey,ShippingModeKey,TransactionTypeKey,OrderStatusKey,DeliveryStatusKey,ActualShippingDays,ScheduledShippingDays,OrderCount,LateOrderCount,CanceledOrderCount,EligibleOrderCount,EligibleActualShippingDays'}
        $biSql += "; WITH Expected AS ($biSource), Missing AS (SELECT $biFields FROM Expected EXCEPT SELECT $biFields FROM dbo.$biTable), Additional AS (SELECT $biFields FROM dbo.$biTable EXCEPT SELECT $biFields FROM Expected) SELECT N'$biTable' AS FactSourceComparison,(SELECT COUNT_BIG(*) FROM Expected) AS JoinedRows,(SELECT COUNT_BIG(*) FROM Missing) AS DifferentExpectedRows,(SELECT COUNT_BIG(*) FROM Additional) AS DifferentActualRows;"
    }
    $biCommand = $biConnection.CreateCommand();$biCommand.CommandText=$biSql;$biCommand.CommandTimeout=180
    $biReader=$biCommand.ExecuteReader();$biSets=New-Object 'System.Collections.Generic.List[object]'
    do {
        if ($biReader.FieldCount -eq 0) { continue }
        $biColumns=@();for($biIndex=0;$biIndex -lt $biReader.FieldCount;$biIndex++){$biColumns += $biReader.GetName($biIndex)}
        $biRows=New-Object 'System.Collections.Generic.List[object]'
        while($biReader.Read()) {
            $biRow=[ordered]@{}
            for($biIndex=0;$biIndex -lt $biReader.FieldCount;$biIndex++) {
                $biValue=$biReader.GetValue($biIndex)
                $biRow[$biColumns[$biIndex]]=if($biValue -is [DBNull]){$null} elseif($biValue -is [bool]){[string][int]$biValue} elseif($biValue -is [DateTime]){$biValue.ToString('o')} elseif($biValue -is [IFormattable]){$biValue.ToString($null,[Globalization.CultureInfo]::InvariantCulture)} else {[string]$biValue}
            }
            $biRows.Add($biRow)
        }
        $biSets.Add([ordered]@{columns=$biColumns;rows=@($biRows.ToArray())})
    } while($biReader.NextResult())
    $biReader.Close()
    $biFKHashes=[ordered]@{}
    foreach($biSpec in @(@('FactOrderItem','OrderItemId'),@('FactOrderDelivery','OrderId'))) {
        $biCommand.CommandText="SELECT $($biSpec[1]),ShippingModeKey FROM dbo.$($biSpec[0]) ORDER BY $($biSpec[1]);"
        $biReader=$biCommand.ExecuteReader();$biBuilder=New-Object Text.StringBuilder
        while($biReader.Read()){[void]$biBuilder.Append($biReader.GetInt32(0)).Append(':').Append($biReader.GetInt32(1)).Append("`n")}
        $biReader.Close();$biSha=[Security.Cryptography.SHA256]::Create()
        $biFKHashes[$biSpec[0]]=([BitConverter]::ToString($biSha.ComputeHash([Text.Encoding]::UTF8.GetBytes($biBuilder.ToString())))).Replace('-','').ToLowerInvariant();$biSha.Dispose()
    }
    $biCsvHash=(Get-FileHash -LiteralPath (Join-Path $biRoot 'data/processed/DataCoSupplyChainDataset_clean.csv') -Algorithm SHA256).Hash.ToLowerInvariant()
    $biRecord=[ordered]@{label=$Label;observed_utc=[DateTime]::UtcNow.ToString('o');server=$Server;database=$Database;csv_sha256=$biCsvHash;result_sets=@($biSets.ToArray());shipping_fk_sha256=$biFKHashes}
    $biPath=Join-Path $biOut ($Label+'.json')
    [IO.File]::WriteAllText($biPath,($biRecord|ConvertTo-Json -Depth 12),[Text.UTF8Encoding]::new($false))
    if($HashQueryFile) {
        $biCommand.CommandText=Get-Content -LiteralPath $HashQueryFile -Raw
        $biReader=$biCommand.ExecuteReader();$biWriter=[IO.StreamWriter]::new((Join-Path $biOut ($Label+'_staging_hashes.csv')),$false,[Text.UTF8Encoding]::new($false))
        try {$biWriter.WriteLine('Order Item Id,SHA256');while($biReader.Read()){$biWriter.WriteLine($biReader.GetValue(0).ToString()+','+$biReader.GetString(1))}} finally {$biWriter.Dispose();$biReader.Close()}
    }
    Write-Output "Captured $Label to $biPath"
} finally {$biConnection.Close();$biConnection.Dispose()}
