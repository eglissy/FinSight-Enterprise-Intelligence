---
trigger: model_decision
description: Apply whenever planning, wireframing, reviewing, implementing, or validating dashboards, Power BI report pages, HTML prototypes, KPI cards, charts, tables, or visual layouts.
---

# Professional Dashboard Design Standards

## 1. Visual Direction & Design System Adherence

All visual deliverables must strictly follow [documentation/design-system.md](../../documentation/design-system.md).

- **Aesthetic Benchmark**: Premium enterprise financial intelligence—inspired by Bloomberg-style analytical density with restraint, modern enterprise Power BI reports, premium SaaS analytics, and executive corporate reporting.
- **Strict Anti-Patterns (Never Use)**:
  - Generic AI-generated dashboard looks (neon glows, glassmorphism gimmicks, decorative gradients)
  - Random or inconsistent color palettes
  - Unnecessary animations or pulsing widgets
  - Overcrowded pages with cramped visuals
  - Decorative charts added just to fill empty canvas space
  - Inconsistent typography, mixed alignment, or unformatted raw numbers

## 2. Mandatory Page-Level Requirements

Every single dashboard page must have:

1. **Defined Business Audience** (e.g., Executive Leadership / CFO / FP&A / Regional Manager).
2. **Specific Analytical Purpose** (one clear theme per page, not a kitchen sink).
3. **Appropriate KPIs** (typically 4–6 top-level KPI cards anchored to targets/prior periods).
4. **Meaningful Visual Hierarchy** (summary KPIs top → trend & drivers middle → breakdown/detail bottom, following natural top-left to bottom-right scanning).
5. **Consistent Formatting** (aligned margins, uniform padding, consistent card headers and borders).
6. **Clear Chart Titles** (state the business question or analytical insight, including unit and timeframe).
7. **Appropriate Chart Types** (line/area for time trends, bar/column for comparisons, waterfall for financial bridges, bullet/variance bars for actual vs. budget, structured tables for exact P&L figures; avoid pie/donut charts with >4 slices and never use 3D charts).
8. **Useful, Predictable Filtering** (global slicers in a dedicated top filter bar or left rail; clearly show active filters).
9. **Correct Financial Number Formatting** (consistent currency symbols, scaling, tabular alignment, polarity-aware green/red indicators paired with directional symbols).
10. **Clear Interpretation** (every visual answers a concrete business question; include brief takeaway annotations or executive commentary where helpful).

## 3. Mandatory Design Review Process

Never jump straight into building a major dashboard page. Follow this gated sequence:

1. **Define Purpose**: State the business objective of the page.
2. **Identify Audience**: Specify who uses it and what decisions they make.
3. **Propose Layout**: Define the grid zones, visual hierarchy, and filter placement.
4. **Define KPIs**: List exact KPIs, formulas, comparisons, and favorable polarity.
5. **Select Visualizations**: Map every visual to the exact business question it answers.
6. **Present Wireframe / Mockup**: Show a clear wireframe or visual prototype.
7. **Review**: Walk through the design choices and trade-offs with the user.
8. **Wait for Approval**: Do not begin final implementation until the user approves.
9. **Implement**: Build faithfully to the approved design and design system.
10. **Validate**: Verify numbers, interactions, typography, contrast, and layout polish.

### Mandatory Three-Alternatives Design Review Rule

Before implementing **each major dashboard** (starting with the flagship Executive Dashboard and continuing across major analytical dashboards), always create **three distinct visual design alternatives** with visual mockups. For each alternative, explicitly explain:
- **Layout & Visual Focus**
- **Advantages**
- **Disadvantages / Trade-Offs**
- **Best-Fit Stakeholder Use Case**

Wait for the user to approve or blend an option before implementing. After implementation in Power BI, **explicitly compare the finished dashboard against the approved design**, correct any visual or layout inconsistencies, capture real screenshots under `documentation/screenshots/`, document approved decisions in `documentation/design-system.md`, and update GitHub documentation.

## 4. Verification Standards (HTML vs. Power BI)

- **HTML Prototypes / Interactive Web Mockups**: Must undergo browser-based visual verification (inspect rendered layout, alignment, responsiveness, contrast, and console cleanliness).
- **Power BI Deliverables**: Verify the **actual Power BI report layout**, visual consistency, theme JSON application, DAX measure values, cross-filtering, slicer sync, tooltips, and drill-through behavior directly. **Never treat an HTML mockup as a finished Power BI report.**
