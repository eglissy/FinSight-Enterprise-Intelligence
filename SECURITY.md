# Security Policy — FinSight Enterprise Intelligence

## Credential & Data Governance
- **Zero Hardcoded Secrets**: FinSight never stores PostgreSQL passwords, GitHub tokens, or API keys in repository files. Local database scripts (`scripts/load_and_validate_postgres.ps1`, `scripts/load_phase8_forecast_postgres.ps1`) consume ephemeral environment variables (`PGPASSWORD`) cleared immediately after execution.
- **Automated Secret Scanning**: Every commit and pull request is audited by `scripts/run_master_qa_audit.py` (Gate `06_secret_scan`) in GitHub Actions CI (`.github/workflows/ci-qa.yml`).
- **Simulated Portfolio Data**: No real corporate financials, customer PII, or proprietary company records exist in this repository.

## Reporting a Vulnerability
If you identify an accidental credential leak, SQL injection risk in utility scripts, or security concern, please open a private security advisory via GitHub Security or contact the repository maintainer directly before public disclosure.
