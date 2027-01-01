---
name: power-bi-dashboard-design
description: >-
  Guides the end-to-end planning, wireframing, multi-option design review,
  implementation, and validation of enterprise Power BI dashboard pages for
  FinSight. Use whenever designing a new Power BI page, creating Executive
  Dashboard design alternatives, defining Power BI theme JSON/layouts, or
  reviewing and auditing an existing Power BI dashboard.
---

# Power BI Dashboard Design

## Purpose

Establish a repeatable, consultant-grade process for designing and validating enterprise Power BI dashboards that adhere to the FinSight Design System ([documentation/design-system.md](../../../documentation/design-system.md)), answer clear business questions, and never sacrifice analytical accuracy for visual decoration.

## Instructions

- **Follow the Design System Strictly**: Apply all color tokens, typography, spacing, grid alignment, KPI card anatomy, chart standards, table conventions, filter placement, and financial number formatting defined in [documentation/design-system.md](../../../documentation/design-system.md).
- **One Page, One Analytical Purpose**: Every dashboard page must serve a specific business audience and answer a cohesive set of business questions. Reject decorative visuals placed only to fill whitespace.
- **No Premature Building**: Never jump directly into building a dashboard without completing the Design Review Gate and receiving explicit user approval.
- **Executive Dashboard Three-Alternatives Rule**: For the main Executive Dashboard, always present **three distinct visual design alternatives**, detailing the layout philosophy, advantages, disadvantages, and best-fit use case of each before selecting a final direction.
- **Teach Design Rationale**: Explain visual hierarchy, chart selection, and Power BI modeling/UX trade-offs clearly (using Albanian in conversation when helpful for understanding; keeping all specs and labels in English).
- **Respect Verification Boundaries**:
  - When producing an HTML prototype/wireframe to preview a concept, verify it visually in the browser (layout, spacing, contrast, responsiveness).
  - Never treat an HTML mockup as a finished Power BI deliverable. For actual Power BI artifacts (`.pbip`, `.pbix`, theme JSON, DAX measures, report pages), verify the real Power BI layout, visual styling, slicer sync, cross-filtering, tooltips, and reconciled numbers.
- **Disclose Synthetic Data**: Include a discreet, clear footer note on every report page whenever simulated/synthetic data is displayed.

## Workflow

Follow the `PLAN → REVIEW → APPROVE → IMPLEMENT → VALIDATE → DOCUMENT` lifecycle:

1. **Define Scope & Audience (PLAN)**:
   - State the page's business purpose, target audience (e.g., CFO, Executive Board, FP&A), and top 3–5 business questions.
   - Verify that underlying data tables and KPIs have passed data quality validation (`data-quality-audit`) and formula definition (`financial-kpi-analysis`).
2. **Design Architecture & KPI Mapping (PLAN)**:
   - Select 4–6 top-band KPIs with exact formulas, comparison baselines (Budget / Prior Year), and favorable polarity.
   - Map every secondary chart or table to a specific business question and select the optimal visual type (e.g., waterfall for variance bridges, line for trends, clustered/variance bar for category comparisons, formatted matrix for P&L detail).
   - Define global slicer placement (top filter bar or collapsible left rail) and cross-filtering/drill-through interactions.
3. **Wireframe & Design Alternatives (REVIEW)**:
   - Produce a clean wireframe or visual mockup aligned to the 12-column / 16:9 canvas (`1280×720` or `1440×810`).
   - For the main **Executive Dashboard**, produce **three distinct design alternatives** with explicit pros and cons for each.
   - Walk through layout decisions with the user and **wait for explicit approval (APPROVE)**.
4. **Build & Style (IMPLEMENT)**:
   - Apply the FinSight Power BI JSON theme tokens (Navy `#14243A` / `#203954`, Teal `#14B8A6` / `#0F766E`, semantic Green/Red, `#F4F6F8` canvas, `#FFFFFF` cards).
   - Configure explicit DAX measures, financial format strings, tabular numerals, clean titles (insight + unit + timeframe), consistent padding, and zero clutter.
   - Configure slicer sync, interaction rules (edit interactions to prevent misleading cross-highlighting), and accessible alt text / tab order.
5. **Visual & Analytical Verification (VALIDATE)**:
   - Reconcile every KPI card, chart total, and matrix subtotal against validated SQL/source control totals.
   - Test edge cases: single-month selection, full-year selection, entity filtering, zero/blank values, and negative variances.
   - Visually inspect alignment, whitespace, text truncation, contrast (WCAG AA), and colorblind-safe directional arrows (`▲`/`▼`).
   - Use browser verification for HTML prototypes; inspect the actual Power BI report artifacts for Power BI deliverables.
6. **Document the Page (DOCUMENT)**:
   - Record the page specification (audience, questions answered, KPIs, visual inventory, slicer behavior, and verification evidence) in `documentation/`.

## Acceptance Criteria

- [ ] Page audience, analytical purpose, and business questions are explicitly documented.
- [ ] Design Review Gate was completed and approved by the user prior to final implementation (including 3 alternatives with pros/cons for the Executive Dashboard).
- [ ] Every visual answers a concrete business question; zero decorative filler charts exist.
- [ ] Visual styling strictly complies with [documentation/design-system.md](../../../documentation/design-system.md) (palette, typography, grid, spacing, financial formatting, polarity-aware indicators).
- [ ] All displayed numbers reconcile to validated source/model totals across multiple filter states.
- [ ] Actual deliverable type was properly verified (browser check for HTML prototypes; direct report/artifact verification for Power BI deliverables).
- [ ] Documentation is updated in English and synthetic data disclosure is present if applicable.
