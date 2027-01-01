---
name: BI / Analytics Enhancement Proposal
about: Propose a new KPI, Power BI module enhancement, SQL mart, or forecasting improvement
title: "[Enhancement] "
labels: enhancement
assignees: ''
---

## Business Question Addressed
*Which stakeholder decision or business question does this enhancement answer?*

## Target Audience & Module
- **Audience**: (e.g., CFO / FP&A / Regional Director / Supply Chain)
- **FinSight Module**: (e.g., Module 1–6 / Data Warehouse / Forecasting)

## Proposed Analytical / Technical Scope
- [ ] Data / SQL Warehouse schema impact (`dw` / `mart`)
- [ ] Explicit DAX measures & polarity convention
- [ ] Power BI visual / Design Review Gate (`documentation/design-system.md`)
- [ ] Reconciliation & QA test criteria (`$0.00` tie-out)

## Acceptance Criteria
1. Reconciles to PostgreSQL `finsight_dw` with `$0.00` variance.
2. Passes `scripts/validate_pbip_integrity.py` and `scripts/run_master_qa_audit.py`.
3. Living documentation and `CHANGELOG.md` updated.
