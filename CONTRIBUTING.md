# Contributing to FinSight Enterprise Intelligence

Thank you for your interest in **FinSight Enterprise Intelligence**! This project adheres to strict enterprise Business Intelligence, Financial Analytics, and Data Quality governance standards defined in [GEMINI.md](./GEMINI.md) and [documentation/design-system.md](./documentation/design-system.md).

## Analytical & Engineering Standards

1. **Zero Fabricated Results**: Never invent numbers, variances, or business conclusions. Every metric must trace directly to validated SQL, Python, or DAX calculations.
2. **Explicit Synthetic Data Labeling**: All datasets in this repository represent **NEXORA GLOBAL** (*Simulated / Synthetic Portfolio Data, `seed=42`*). Never remove synthetic disclosures from docs, reports, or dashboard footers.
3. **Immutable Raw Layer**: Never edit `data/01_raw/` directly. All transformations must live in reproducible scripts under `scripts/` or `sql/`.
4. **Mandatory Validation Before PR**:
   ```bash
   python scripts/validate_pbip_integrity.py
   python scripts/run_master_qa_audit.py
   ```
   Both scripts must return `PASS` (`0` errors) and pass the GitHub Actions CI workflow (`.github/workflows/ci-qa.yml`).

## Commit & Pull Request Conventions
- Use **Conventional Commits** (`feat:`, `fix:`, `docs:`, `data:`, `test:`, `ci:`, `chore:`).
- Update affected living documentation (`README.md`, `CHANGELOG.md`, `documentation/dax-documentation.md`, `documentation/project-progress.md`) in the same PR.
- Never commit database passwords, `.env` files, personal tokens, or local `.pbi/` cache binaries.
