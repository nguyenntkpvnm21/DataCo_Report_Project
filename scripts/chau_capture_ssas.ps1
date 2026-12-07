# Read-only schema discovery and execution of reviewed SELECT MDX for a named cube.
# No cube is created, processed, deployed or modified. No credentials are persisted.
param(
    [string]$Server = 'localhost',
    [string]$Catalog,
    [string]$Cube,
    [string]$QueryManifest,
    [string]$OutputDirectory = (Join-Path $env:TEMP 'bi_chau_ssas_stage/cube_capture')
)
$ErrorActionPreference='Stop'
Add-Type -Path 'C:/Program Files/Microsoft.NET/ADOMD.NET/160/Microsoft.AnalysisServices.AdomdClient.dll'
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
function Convert-BiTable($Table, $Allowed) {
    $biRows=@()
    foreach($biRow in $Table.Rows) {
        $biObject=[ordered]@{}
        foreach($biColumn in $Table.Columns) {
            if($Allowed -contains $biColumn.ColumnName) {
                $biValue=$biRow[$biColumn.ColumnName]
                $biObject[$biColumn.ColumnName]=if($biValue -is [DBNull]) {$null} else {[string]$biValue}
            }
        }
        $biRows += $biObject
    }
    return ,$biRows
}
$biBuilder=New-Object System.Data.Common.DbConnectionStringBuilder
$biBuilder['Data Source']=$Server
$biBuilder['Connect Timeout']=5
if($Catalog) {$biBuilder['Initial Catalog']=$Catalog}
$biConnection=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection($biBuilder.ConnectionString)
try {
    $biConnection.Open()
    if(-not $Catalog) {
        $biData=$biConnection.GetSchemaDataSet('DBSCHEMA_CATALOGS',$null)
        $biCatalogs=Convert-BiTable $biData.Tables[0] @('CATALOG_NAME')
        @{observed_utc=[DateTime]::UtcNow.ToString('o');server_alias=$Server;catalogs=$biCatalogs;queries_executed=0} |
            ConvertTo-Json -Depth 10 | Set-Content -Encoding UTF8 (Join-Path $OutputDirectory 'catalogs.json')
        Write-Output 'Catalog metadata captured. Supply an identified DataCo catalog for cube discovery.'
        return
    }
    $biAllowed=@('CUBE_NAME','DIMENSION_NAME','DIMENSION_UNIQUE_NAME','DIMENSION_TYPE','HIERARCHY_NAME',
        'HIERARCHY_UNIQUE_NAME','LEVEL_NAME','LEVEL_UNIQUE_NAME','LEVEL_NUMBER','MEASURE_NAME','MEASURE_UNIQUE_NAME',
        'MEASUREGROUP_NAME','MEASURE_AGGREGATOR','DATA_TYPE','EXPRESSION')
    $biMetadata=[ordered]@{observed_utc=[DateTime]::UtcNow.ToString('o');server_alias=$Server;catalog=$Catalog}
    foreach($biSchema in @('MDSCHEMA_CUBES','MDSCHEMA_DIMENSIONS','MDSCHEMA_HIERARCHIES','MDSCHEMA_LEVELS','MDSCHEMA_MEASURES','MDSCHEMA_MEASUREGROUP_DIMENSIONS')) {
        $biData=$biConnection.GetSchemaDataSet($biSchema,$null)
        $biMetadata[$biSchema]=Convert-BiTable $biData.Tables[0] $biAllowed
    }
    $biMetadata | ConvertTo-Json -Depth 12 | Set-Content -Encoding UTF8 (Join-Path $OutputDirectory 'metadata.json')
    if(-not $QueryManifest) { Write-Output 'Schema metadata captured. No MDX executed.';return }
    if(-not $Cube) {throw 'A verified DataCo cube name is required before query execution.'}
    if(-not @($biMetadata['MDSCHEMA_CUBES'] | Where-Object {$_.CUBE_NAME -ceq $Cube}).Count) {throw 'Requested cube is absent from discovered metadata.'}
    $biManifest=Get-Content -Raw -Encoding UTF8 -LiteralPath $QueryManifest | ConvertFrom-Json
    if($biManifest.catalog -cne $Catalog -or $biManifest.cube -cne $Cube -or $biManifest.reviewed_physical_names -ne $true) {throw 'Manifest must identify the actual catalog/cube and reviewed physical names.'}
    foreach($biQuery in $biManifest.queries) {
        if(-not $biQuery.test_id -or -not $biQuery.context_sha256 -or -not $biQuery.path) {throw 'Query provenance is incomplete.'}
        $biQueryPath=[IO.Path]::GetFullPath((Join-Path (Split-Path -Parent ([IO.Path]::GetFullPath($QueryManifest))) $biQuery.path))
        $biText=Get-Content -Raw -Encoding UTF8 -LiteralPath $biQueryPath
        if($biText -notmatch '(?is)\bSELECT\b' -or $biText -match '(?is)\b(CREATE|ALTER|DROP|UPDATE|INSERT|DELETE|CALL|DRILLTHROUGH)\b') {throw 'Only reviewed read-only SELECT MDX is permitted.'}
        $biCommand=$biConnection.CreateCommand();$biCommand.CommandTimeout=60;$biCommand.CommandText=$biText
        $biReader=$biCommand.ExecuteReader();$biResult=@()
        try {
            while($biReader.Read()) {
                $biRow=[ordered]@{}
                for($biIndex=0;$biIndex -lt $biReader.FieldCount;$biIndex++) {
                    $biValue=$biReader.GetValue($biIndex)
                    $biRow[$biReader.GetName($biIndex)]=@{value=if($biValue -is [DBNull]) {$null} elseif($biValue -is [IFormattable]) {$biValue.ToString($null,[Globalization.CultureInfo]::InvariantCulture)} else {[string]$biValue};data_type=$biReader.GetFieldType($biIndex).FullName}
                }
                $biResult += $biRow
            }
        } finally {$biReader.Close()}
        $biRecord=@{test_id=$biQuery.test_id;context_sha256=$biQuery.context_sha256;executed=$true;
            observed_utc=[DateTime]::UtcNow.ToString('o');server_alias=$Server;catalog=$Catalog;cube=$Cube;
            query_sha256=(Get-FileHash -LiteralPath $biQueryPath -Algorithm SHA256).Hash;rows=$biResult}
        $biName=$biQuery.test_id -replace '[^A-Za-z0-9_-]','_'
        $biOutput=Join-Path $OutputDirectory ($biName+'.json')
        if(Test-Path -LiteralPath $biOutput) {throw 'Existing cube evidence will not be overwritten; use a new output directory.'}
        $biRecord | ConvertTo-Json -Depth 12 | Set-Content -Encoding UTF8 -LiteralPath $biOutput
    }
} finally {if($biConnection.State -ne 'Closed') {$biConnection.Close()}}
