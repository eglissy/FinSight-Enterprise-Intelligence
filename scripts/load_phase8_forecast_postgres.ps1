<#
.SYNOPSIS
    FinSight Enterprise Intelligence — Phase 8 Forecast Loader & SQL QA Runner
.DESCRIPTION
    Loads data/02_staging/fact_forecast_clean.csv (6,912 rows) into PostgreSQL
    dw.fact_forecast, creates analytical mart views, and runs 4-gate SQL reconciliation.
    NEVER hardcodes passwords. Uses PGPASSWORD env var or prompts via psql.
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
    else { throw "psql.exe not found." }
}

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$CsvPath = (Join-Path $RepoRoot "data\02_staging\fact_forecast_clean.csv") -replace '\\', '/'

Write-Host "Using psql: $PsqlPath" -ForegroundColor Cyan
Write-Host "Loading dw.fact_forecast <- $CsvPath" -ForegroundColor Cyan

& $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d $DbName -v ON_ERROR_STOP=1 -f (Join-Path $RepoRoot "sql\07_load_fact_forecast.sql")
if ($LASTEXITCODE -ne 0) { throw "Failed 07_load_fact_forecast.sql" }

& $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d $DbName -v ON_ERROR_STOP=1 -c "\copy staging.fact_forecast FROM '$CsvPath' WITH (FORMAT csv, HEADER true, NULL '');"
if ($LASTEXITCODE -ne 0) { throw "Failed \copy staging.fact_forecast" }

$qaOut = Join-Path $RepoRoot "documentation\phase-8-forecasting-scenarios\phase8_postgres_reconciliation.csv"
& $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d $DbName -v ON_ERROR_STOP=1 -f (Join-Path $RepoRoot "sql\07b_promote_forecast.sql")
if ($LASTEXITCODE -ne 0) { throw "Failed 07b_promote_forecast.sql" }

& $PsqlPath -h $PgHost -p $PgPort -U $PgUser -d $DbName -v ON_ERROR_STOP=1 --csv -c "SELECT * FROM mart.vw_strategic_scenarios_fy2026;" | Out-File -FilePath $qaOut -Encoding utf8
Write-Host "Phase 8 dw.fact_forecast loaded & validated! Saved summary to $qaOut" -ForegroundColor Green
