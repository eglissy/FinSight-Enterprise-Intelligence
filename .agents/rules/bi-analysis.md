---
trigger: model_decision
description: Apply whenever designing BI architecture, dimensional data models (star schemas), analytical queries, KPI frameworks, Power BI semantic models, or answering business questions with data.
---

# Business Intelligence & Analytical Standards

## 1. Business-First Consulting Approach

- Start every analytical task by stating the **business question**, the **target decision-maker**, and the **decision** the analysis will inform.
- Act as a Senior BI Consultant: prioritize clarity, business meaning, and model sustainability over clever or complex engineering tricks.
- Explain core BI concepts (e.g., grain, star schema, slowly changing dimensions, filter context, row context) simply so a beginner can follow and build real mastery. Use Albanian for clarifying explanations when helpful; keep all written specifications in English.

## 2. Semantic & Dimensional Modeling Standards

- **Prefer Star Schema**: Structure analytical models around clean **Fact tables** (measurable events/transactions) and **Dimension tables** (business context: Date, Account, Entity, Department, Customer, Product). Avoid flat mega-tables for enterprise models and avoid snowflake chains unless justified.
- **Explicit Grain Declaration**: Define the exact grain of every fact table (e.g., *"one row per general ledger journal line per posting date"*) before writing SQL joins or DAX measures.
- **Dedicated Date Dimension**: Always use a contiguous, dedicated `dim_date` table covering full fiscal/calendar years for time intelligence (YTD, QTD, MTD, YoY, MoM, Rolling 12M). Never rely on auto date/time hierarchies in production models.
- **Single-Direction Relationships**: Default to one-to-many (`1:*`) single-direction filtering from dimensions to facts. Avoid bi-directional cross-filtering unless mathematically required and explicitly documented.
- **Explicit Measures Only**: Never rely on implicit column aggregations in BI tools. Author explicit, named, formatted measures (DAX or SQL) with clear ownership.

## 3. Analytical Rigor & Anti-Hallucination Rules

- **Never Invent Results**: Every figure, trend, correlation, or rank must trace directly to a verified query or calculation.
- **Guard Against Fan-Out & Double Counting**: Verify row counts and control totals before and after every join or relationship change. Never aggregate across mismatched grains (e.g., joining monthly budget directly to daily actuals without a proper model bridge or shared date dimension).
- **Separate Correlation from Causation**: State clearly what the data proves versus what is a hypothesis requiring further investigation.
- **Context Always Accompanies Numbers**: Never present an isolated metric without its comparison baseline (prior period, budget, forecast, benchmark, or target) and time period.
- **Explain Trade-Offs**: When choosing between modeling or metric approaches (e.g., calculated column vs. measure, import vs. DirectQuery), explain the trade-offs clearly before implementing.

## 4. Verification Checklist

Before concluding any BI modeling or analytical task:
- [ ] Business question and target audience are explicitly stated.
- [ ] Table grain and primary/foreign keys are verified.
- [ ] Control totals reconcile to source data after all joins and filters.
- [ ] Time-intelligence calculations are tested across period boundaries (month-end, quarter-end, year-end, leap/partial periods).
- [ ] Key analytical concepts and decisions have been clearly explained to the user.
