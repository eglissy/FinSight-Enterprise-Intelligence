---
trigger: model_decision
description: Apply whenever creating, updating, or reviewing project documentation, READMEs, data dictionaries, KPI glossaries, architecture notes, design specs, or executive reports.
---

# Professional Documentation Standards

## 1. Language & Audience Policy

- **Project Documentation (Files)**: Write all documentation files (`README.md`, `documentation/*.md`, data dictionaries, KPI definitions, architecture docs, SQL/DAX comments, and executive reports) in crisp, professional **English**.
- **Interactive Explanations (Chat)**: Explain decisions, architecture choices, BI concepts, and step-by-step reasoning in **Albanian** whenever helpful for the user's learning and clarity.

## 2. Living Documentation & Automated GitHub Management Principle

- Documentation and version control are automatic, mandatory deliverables on every meaningful milestone—never ask the user whether routine docs, `README.md`, `project-progress.md`, or `CHANGELOG.md` should be updated.
- Every milestone in `PLAN → REVIEW → APPROVE → IMPLEMENT → VALIDATE → DOCUMENT` must leave behind:
  1. Verified implementation
  2. Updated canonical documentation in `documentation/` and root `README.md`
  3. Updated project tracker (`documentation/project-progress.md`) with Phase, Task, Status, Deliverable, Validation, Completion Date, and Commit Reference
  4. Updated changelogs (`CHANGELOG.md` and `documentation/changelog.md`)
  5. Clean Conventional Commit (`feat:`, `docs:`, `data:`, `fix:`, `test:`, `chore:`) after inspecting diffs and checking for secrets/oversized files
  6. Automatic `git push` to the configured GitHub remote (if blocked by missing remote or auth, preserve local commits, report the exact problem honestly, and never claim sync succeeded)
- When dashboards or reports are completed, capture real screenshots where supported, save under `documentation/screenshots/`, describe their analytical purpose, and update `README.md`. Never fabricate screenshots.

### Canonical Documentation Suite (`documentation/`)

Maintain all core living documents (and add phase/topic docs as needed):
- `project-overview.md`, `business-requirements.md`, `project-scope.md`, `architecture.md`
- `data-dictionary.md`, `data-quality-report.md`, `kpi-definitions.md`, `financial-methodology.md`
- `sql-documentation.md`, `dax-documentation.md`, `forecasting-methodology.md`, `business-insights.md`
- `technical-decisions.md`, `testing-and-validation.md`, `project-progress.md`, `changelog.md`
- Plus root `README.md` and root `CHANGELOG.md`.

### Required Milestone Documentation Fields

For every meaningful completed task, explicitly document:
- What was done and files created/modified
- Analytical/technical methodology
- Important decisions and trade-offs
- Validation and reconciliation results
- Problems, risks, and limitations
- Updated tracker entry and Git commit reference

## 3. Required Documentation Structure & Clarity

Every documentation artifact must be structured for both executive readers and technical reviewers:

- **Clear Title & Purpose**: Open with what the document covers and who it is for.
- **Status & Data Disclosure**: Clearly note document status (e.g., Draft / Approved / Active) and explicitly flag if referenced datasets are synthetic or simulated.
- **Scannable Formatting**: Use clear headings, Markdown tables for dictionaries/KPI catalogs/design tokens, and concise bullet points instead of dense walls of text.
- **Traceable Formulas & Sources**: Link metrics to exact source tables, SQL views, or DAX measure names so every number is auditable.
- **Version / Change Notes**: When making significant updates to core specs (such as the design system or KPI catalog), record what changed and why.

## 4. Quality & Accuracy Checks

Before marking any documentation update complete:
- [ ] Written in professional, typo-free English.
- [ ] All referenced file paths, table names, column names, and KPI formulas match actual workspace files.
- [ ] No unverified analytical claims or placeholder ("TBD") sections left unmarked.
- [ ] Easy for a beginner to read while remaining rigorous enough for an enterprise portfolio or stakeholder review.
