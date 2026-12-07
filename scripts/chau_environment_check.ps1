# Read-only environment probe. No services, databases or configurations are changed.
param([string]$OutputPath = (Join-Path $PSScriptRoot '../reports/validation/environment.json'))
$ErrorActionPreference = 'Continue'
$biSqlOutput = (& sqlcmd -S . -E -d master -l 5 -b -Q "SELECT name,state_desc FROM sys.databases WHERE name=N'DataCoDW';" 2>&1 | Out-String)
$biSqlExit = $LASTEXITCODE
$biCatalogs = @()
$biCubeSchemas = @()
$biSsasError = $null
try {
    Add-Type -Path 'C:/Program Files/Microsoft.NET/ADOMD.NET/160/Microsoft.AnalysisServices.AdomdClient.dll'
    $biConnection = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection('Data Source=localhost;Connect Timeout=5')
    $biConnection.Open()
    $biSchemas = $biConnection.GetSchemaDataSet('DBSCHEMA_CATALOGS', $null)
    $biCatalogs = @($biSchemas.Tables[0] | ForEach-Object { $_.CATALOG_NAME })
    $biConnection.Close()
    foreach ($biCatalog in $biCatalogs) {
        $biCubeConnection = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost;Initial Catalog=$biCatalog;Connect Timeout=5")
        $biCubeConnection.Open()
        $biCubeData = $biCubeConnection.GetSchemaDataSet('MDSCHEMA_CUBES', $null)
        $biCubeSchemas += [ordered]@{catalog=$biCatalog; cube_names=@($biCubeData.Tables[0] | ForEach-Object {$_.CUBE_NAME})}
        $biCubeConnection.Close()
    }
} catch { $biSsasError = $_.Exception.Message }
$biRecord = [ordered]@{
    checked_utc = [DateTime]::UtcNow.ToString('o')
    host_alias = 'local workstation'
    database_endpoint = '.'
    requested_database = 'DataCoDW'
    sql_exit_code = $biSqlExit
    sql_output = $biSqlOutput
    ssas_endpoint = 'localhost'
    ssas_catalogs = $biCatalogs
    ssas_cube_metadata = $biCubeSchemas
    ssas_error = $biSsasError
    services = @(Get-Service | Where-Object { $_.DisplayName -match 'SQL Server' } | Select-Object Name, @{Name='Status';Expression={$_.Status.ToString()}})
    excel_installed = Test-Path 'C:/Program Files/Microsoft Office/root/Office16/EXCEL.EXE'
    power_bi_installed = Test-Path 'C:/Program Files/Microsoft Power BI Desktop/bin/PBIDesktop.exe'
    note = 'Only catalog and cube-name schema metadata was inspected. No unrelated cube data, load or deployment was attempted. Execution-policy override was process-scoped for this local probe only.'
}
$biRecord | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 -LiteralPath $OutputPath
Write-Output "Saved read-only environment evidence to $OutputPath"
