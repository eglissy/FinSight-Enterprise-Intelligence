---
name: business-insight-generation
description: >-
  Converts validated BI metrics, financial variances, trends, and segment
  breakdowns into structured root-cause business insights and prioritized
  recommendations. Use whenever interpreting dashboard results, diagnosing
  revenue or margin shifts, explaining anomalies, or helping stakeholders move
  from "what happened" to "why it happened" and "what to do next".
---

# Business Insight Generation

## Purpose

Bridge the gap between raw BI numbers and executive decision-making by applying structured analytical decomposition (price/volume/mix, segment contribution, cohort/trend analysis) to uncover genuine business drivers without inventing unsupported stories.

## Instructions

- **Evidence Before Narrative**: Every insight must be grounded in verified data slices. Never invent external explanations (e.g., "competitor pricing" or "macro slowdown") unless supported by actual data in the workspace—label unproven possibilities explicitly as **Hypotheses to Investigate**.
- **Separate Fact from Interpretation**: Clearly distinguish:
  1. **Observation (What Happened)**: Exact verified metric movement, period, and comparison.
  2. **Driver Decomposition (Where & Why)**: Quantified contribution by segment, product, region, customer tier, cost center, or price/volume/mix.
  3. **Business Implication (So What?)**: Material impact on margin, cash flow, target attainment, or run-rate.
  4. **Recommended Action / Next Check (Now What?)**: Concrete business lever or follow-up analytical deep dive.
- **Materiality Filter**: Focus on the 20% of drivers explaining 80% of the variance. Quantify each driver's share of the total change (e.g., *"Enterprise EMEA accounted for 68% ($1.4M) of the $2.1M revenue shortfall"*).
- **Avoid Analytical Traps**:
  - Watch for **Simpson's Paradox** (mix shifts masking segment-level trends).
  - Watch for **small-base distortion** (`+400%` growth on a `$5K` line item is immaterial next to `-4%` on a `$20M` core line).
  - Watch for **seasonality & calendar effects** (fewer billing days, holiday timing, one-off timing shifts vs. structural run-rate shifts).
- **Coach the User**: Explain the analytical thinking framework used (e.g., variance bridge, mix-shift decomposition) clearly—using Albanian in chat when helpful, and English in saved documentation.

## Workflow

1. **Frame the Core Question (PLAN)**:
   - Define the specific metric movement or business question being investigated (e.g., *"Why did Gross Margin decline by 180 bps in Q3 despite 6% revenue growth?"*).
   - Confirm that the underlying data has passed validation (`data-quality-audit`) and formula checks (`financial-kpi-analysis`).
2. **Decompose the Variance (IMPLEMENT / ANALYZE)**:
   - Slice the total variance across key business dimensions (Region, Product Line, Customer Segment, Channel, Cost Category, Time).
   - Separate structural trends from one-time anomalies or timing shifts.
   - Where data supports it, decompose revenue/margin shifts into **Volume**, **Price/Rate**, and **Product/Customer Mix** effects.
3. **Rank & Synthesize Insights (REVIEW)**:
   - Rank findings by financial materiality (dollar or bps impact).
   - Structure each insight cleanly: **Headline → Verified Evidence → Quantified Driver → Business Impact → Recommended Action (or Hypothesis to Validate)**.
   - Check that every insight is non-obvious, accurate, and directly tied to a business lever.
4. **Cross-Check Logic & Math (VALIDATE)**:
   - Verify that driver contributions sum cleanly to the headline variance (bridge reconciliation).
   - Double-check for mix-shift distortions, small-base percentages, or partial-period bias.
   - Confirm no unverified causal claims are stated as facts.
5. **Deliver & Document (DOCUMENT)**:
   - Present prioritized insights clearly to the user (with beginner-friendly explanation of the analytical method) and log verified findings in project documentation or feed them into `executive-report-writing`.

## Acceptance Criteria

- [ ] Every insight follows the structured flow: Observation → Quantified Driver → Business Implication → Action / Next Check.
- [ ] Driver contributions are quantified and reconciled to the overall metric movement.
- [ ] Facts proven by data are strictly separated from hypotheses requiring further investigation.
- [ ] Materiality is prioritized (small-base noise filtered out; mix shifts and seasonality checked).
- [ ] Zero invented numbers or unsupported business narratives exist.
- [ ] Findings are written in professional English in project docs (with clear teaching context for the user).
