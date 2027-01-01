# Changelog — FinSight Enterprise Intelligence

All notable changes, milestones, documentation updates, and verified deliverables for **FinSight Enterprise Intelligence** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) conventions.

---

## [Unreleased]

### Added
- **Phase 2: Data Research Complete** (`2027-01-01`):
  - Evaluated and scored 5 public commercial/BI datasets (`SQLBI Contoso Data Generator`, `AdventureWorksDW`, `DataCo Smart Supply Chain`, `Olist Brazilian E-Commerce`, `Global Superstore`) in `documentation/phase-2-data-research/01-public-dataset-evaluation.md`.
  - Grounded NEXORA GLOBAL's financial calibration corridor in publicly reported industrial-technology financial ratios (Schneider Electric, Rockwell Automation, Honeywell).
  - Authored `documentation/phase-2-data-research/02-final-data-design-specification.md` specifying ~150,000 sales line items, monthly `fact_expenses`, monthly `fact_budget`, 8 conformed dimensions, seasonality profile, supplier COGS inflation & customer concentration signals, and controlled Phase 3 raw data anomalies (`RANDOM_SEED = 42`).
  - Verified local environment readiness (`Python 3.14.4` available; PostgreSQL `psql` flagged as Phase 4 prerequisite) and configured GitHub remote `origin`.
- **Automated GitHub & Documentation Governance** (`2027-01-01`):
  - Codified permanent GitHub Repository Manager and Documentation Manager rules in `GEMINI.md` and `.agents/rules/documentation.md`.
  - Added root `README.md`, root `CHANGELOG.md`, and security-focused `.gitignore`.
  - Initialized complete 16-document living documentation suite under `documentation/` (`project-overview.md`, `business-requirements.md`, `project-scope.md`, `architecture.md`, `data-dictionary.md`, `data-quality-report.md`, `kpi-definitions.md`, `financial-methodology.md`, `sql-documentation.md`, `dax-documentation.md`, `forecasting-methodology.md`, `business-insights.md`, `technical-decisions.md`, `testing-and-validation.md`, `project-progress.md`, `changelog.md`).
  - Initialized local Git repository (`main` branch) for automated milestone version control.
- **Phase 1: Business Discovery Complete** (`2027-01-01`):
  - Created full 10-document Phase 1 discovery suite under `documentation/phase-1-business-discovery/` (`FS-P1-01` through `FS-P1-10` plus index `README.md`).
  - Defined fictional multinational enterprise scenario **NEXORA GLOBAL** (3 Business Units, 6 Departments, 8 Countries across 3 Regions).
  - Specified 20 concrete business questions (`BQ-01`–`BQ-20`), 6 stakeholder groups, and **41 standardized KPIs** (`KPI-01`–`KPI-41`) across all 6 FinSight modules.
  - Authored Initial Data Strategy (research-first public evaluation + hybrid/synthetic labeling controls) and Conceptual Multi-Fact Star Schema ERD & Enterprise Bus Matrix.
  - Created 16-week, 11-phase Project Roadmap, tailored Learning Roadmap, and Risk & Assumptions Register with 5 Phase-1 approval decisions.
- **Phase 0: Antigravity Workspace Optimization & Design System** (`2027-01-01`):
  - Created root `GEMINI.md` project constitution with Senior BI Consultant standards, bilingual coaching policy, data integrity principles, and 6-stage lifecycle (`PLAN → REVIEW → APPROVE → IMPLEMENT → VALIDATE → DOCUMENT`).
  - Created 5 specialized agent rules under `.agents/rules/` (`bi-analysis.md`, `financial-analysis.md`, `data-quality.md`, `dashboard-design.md`, `documentation.md`).
  - Created 6 reusable agent skills under `.agents/skills/` (`power-bi-dashboard-design`, `financial-kpi-analysis`, `sql-analytics`, `data-quality-audit`, `executive-report-writing`, `business-insight-generation`).
  - Created enterprise design system in `documentation/design-system.md` with refined WCAG AA contrast tokens, typography, 12-column Power BI grid, financial number formatting, polarity rules, and starter Power BI JSON theme reference.
