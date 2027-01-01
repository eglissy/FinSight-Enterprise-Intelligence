# Phase 2: Data Research — FinSight Enterprise Intelligence

**Status**: Completed & Validated (`OVERALL_PASSED = True`, `6 / 6` Checks) — Awaiting Approval to Start Phase 3  
**Enterprise Scenario**: **NEXORA GLOBAL** *(Fictional Multinational Enterprise — Simulated Portfolio Data)*  
**Lifecycle Stage**: `PLAN → REVIEW → APPROVE → IMPLEMENT → VALIDATE → DOCUMENT`

---

## Phase 2 Deliverables Index

| Doc ID | Deliverable | File | Purpose |
| :--- | :--- | :--- | :--- |
| `FS-P2-01` | **Public Dataset Evaluation & Industry Benchmarks** | [01-public-dataset-evaluation.md](./01-public-dataset-evaluation.md) | Objective scoring of 5 public datasets (Contoso, AdventureWorksDW, DataCo, Olist, Global Superstore) and verified FY2024 industry filings. |
| `FS-P2-02` | **Final Data Design Specification** | [02-final-data-design-specification.md](./02-final-data-design-specification.md) | Approved schema blueprint (~150k sales, monthly OpEx & Budgets, 8 conformed dimensions), controlled <1% anomaly plan, and explicit 48-month forecasting limitations. |
| `FS-P2-03` | **Benchmark Sources & Generator Methodology** | [03-benchmark-sources-and-methodology.md](./03-benchmark-sources-and-methodology.md) | Official filing dates/references (Schneider Electric 2024 URD, Rockwell Automation FY2024 10-K, Honeywell 2024 10-K), assumption mapping, and deterministic `seed=42` methodology. |
| `FS-P2-04` | **Data Quality Baseline & Validation Report** | [04-data-quality-baseline-report.md](./04-data-quality-baseline-report.md) | Post-generation proof: record counts, FK integrity vs. ground truth, `$0.00` row-math errors, benchmark corridor validation, and `13 / 13` identical SHA-256 reproducibility hashes. |

## Executable Artifacts Created
- [scripts/generator_config.json](../../scripts/generator_config.json) — Transparent configuration (`seed=42`, seasonality, BU calibration, anomaly counts).
- [scripts/generate_nexora_erp_data.py](../../scripts/generate_nexora_erp_data.py) — Deterministic synthetic ERP generator outputting immutable raw CSVs to `data/01_raw/`, ground truth to `data/00_ground_truth/`, and 50-row GitHub samples to `data/samples/`.
- [scripts/validate_phase2_generation.py](../../scripts/validate_phase2_generation.py) — Automated 6-gate validation & dual-run SHA-256 reproducibility verifier.

---

## Gate Status

- **Option C Approved & Validated**: All 6 validation checks passed (`OVERALL_PASSED = True`).
- **Next Gate**: Awaiting approval to proceed to **Phase 3: Data Cleaning & Quality Audit** (cleaning `data/01_raw/` into `data/02_staging/` while keeping `data/01_raw/` strictly immutable).
