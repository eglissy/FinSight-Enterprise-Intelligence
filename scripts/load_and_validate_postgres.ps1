<#
.SYNOPSIS
    FinSight Enterprise Intelligence — Phase 4 PostgreSQL Warehouse Loader & QA Runner
.DESCRIPTION
    Executes sql/01..06 against local PostgreSQL using standard psql and \copy.
    NEVER hardcodes passwords. Reads PGHOST, PGPORT, PGUSER, PGDATABASE, and PGPASSWORD
    from environment variables (or prompts interactively via psql if PGPASSWORD is unset).
.EXAMPLE
    $env:PGPASSWORD = '<your_postgres_password>'
    .\scripts\load_and_validate_postgres.ps1
#>

param(
    [string]$PgHost = $(if ($env:PGHOST) { $env:PGHOST } else { "localhost" }),
    [string]$PgPort = $(if ($env:PGPORT) { $env:PGPORT } else { "5432" }),
    [string]$PgUser = $(if ($env:PGUSER) { $env:PGUSER } else { "postgres" }),
    [string]$DbName = $(if ($env:PGDATABASE) { $env:PGDATABASE } else { "finsight_dw" }),
    [string]$PsqlPath = "C:\Program Files\PostgreSQL\19\bin\psql.exe"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $PsqlPath)) {
    $found = Get-ChildItem "C:\Program Files\PostgreSQL\*\bin\psql.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { $PsqlPath = $found.FullName }
    else { throw "psql.exe not found. Please install PostgreSQL or pass -PsqlPath." }
}

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$StageDir = (Join-Path $RepoRoot "data\02_staging") -replace '\\', '/'

Write-Host "Using psql: $PsqlPath" -ForegroundColor Cyan
Write-Host "Target DB : ${PgUser}@${PgHost}:${PgPort}/${DbName}" -ForegroundColor Cyan

# 1. Create database if it does not exist
$dbExists = & $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname = '$DbName';"
if ($LASTEXITCODE -ne 0) { throw "Failed connecting to PostgreSQL server." }

if (("$dbExists").Trim() -ne "1") {
    Write-Host "Creating database '$DbName'..." -ForegroundColor Yellow
    & $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE $DbName;"
    if ($LASTEXITCODE -ne 0) { throw "Failed creating database $DbName." }
} else {
    Write-Host "Database '$DbName' already exists." -ForegroundColor Green
}

# 2. Run 01_create_schemas.sql and 02_staging_tables.sql
& $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d $DbName -v ON_ERROR_STOP=1 -f (Join-Path $RepoRoot "sql\01_create_schemas.sql")
if ($LASTEXITCODE -ne 0) { throw "Failed running 01_create_schemas.sql" }

& $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d $DbName -v ON_ERROR_STOP=1 -f (Join-Path $RepoRoot "sql\02_staging_tables.sql")
if ($LASTEXITCODE -ne 0) { throw "Failed running 02_staging_tables.sql" }

# 3. Bulk-load all 12 cleaned staging CSVs via client-side \copy
$copyMap = @(
    @("staging.dim_date",          "$StageDir/dim_date.csv"),
    @("staging.dim_geography",     "$StageDir/dim_geography.csv"),
    @("staging.dim_business_unit", "$StageDir/dim_business_unit.csv"),
    @("staging.dim_department",    "$StageDir/dim_department.csv"),
    @("staging.dim_account",       "$StageDir/dim_account.csv"),
    @("staging.dim_scenario",      "$StageDir/dim_scenario.csv"),
    @("staging.dim_supplier",      "$StageDir/dim_supplier.csv"),
    @("staging.dim_product",       "$StageDir/dim_product.csv"),
    @("staging.dim_customer",      "$StageDir/dim_customer.csv"),
    @("staging.fact_sales",        "$StageDir/fact_sales_clean.csv"),
    @("staging.fact_expenses",     "$StageDir/fact_expenses_clean.csv"),
    @("staging.fact_budget",       "$StageDir/fact_budget_clean.csv")
)

foreach ($pair in $copyMap) {
    $tbl = $pair[0]
    $csv = $pair[1]
    Write-Host "Loading $tbl <- $csv"
    & $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d $DbName -v ON_ERROR_STOP=1 -c "\copy $tbl FROM '$csv' WITH (FORMAT csv, HEADER true, NULL '');"
    if ($LASTEXITCODE -ne 0) { throw "Failed loading $tbl" }
}

# 4. Run 03_dw_dimensions.sql, 04_dw_facts.sql, 05_analytical_marts.sql
foreach ($script in @("sql\03_dw_dimensions.sql", "sql\04_dw_facts.sql", "sql\05_analytical_marts.sql")) {
    Write-Host "Executing $script..." -ForegroundColor Cyan
    & $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d $DbName -v ON_ERROR_STOP=1 -f (Join-Path $RepoRoot $script)
    if ($LASTEXITCODE -ne 0) { throw "Failed running $script" }
}

# 5. Run 06_reconciliation_checks.sql and save QA output
$qaOut = Join-Path $RepoRoot "data\02_staging\phase4_postgres_reconciliation.csv"
Write-Host "Executing 06_reconciliation_checks.sql..." -ForegroundColor Cyan
& $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d $DbName -v ON_ERROR_STOP=1 -f (Join-Path $RepoRoot "sql\06_reconciliation_checks.sql")
if ($LASTEXITCODE -ne 0) { throw "Failed running 06_reconciliation_checks.sql" }

& $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d $DbName -v ON_ERROR_STOP=1 --csv -f (Join-Path $RepoRoot "sql\06_reconciliation_checks.sql") | Out-File -FilePath $qaOut -Encoding utf8
Write-Host "Saved reconciliation results to $qaOut" -ForegroundColor Green
