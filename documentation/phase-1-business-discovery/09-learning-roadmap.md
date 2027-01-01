# Tailored 16-Week Learning Roadmap — FinSight Enterprise Intelligence

**Document ID**: `FS-P1-09`  
**Status**: Phase 1 Draft — Pending Approval  
**Learner Profile**: B.Sc. in Informatics · M.Sc. Candidate in Information Systems Engineering · Beginner in Power BI, Analytical SQL, DAX, and Advanced Excel  
**Coaching Policy**: Difficult concepts explained step by step in **Albanian** during sessions; all technical artifacts and documentation written in **English**.

---

## 1. Leveraging Your Informatics & Information Systems Background

You already have a major head start! Rather than learning BI from scratch, we will map every new BI/financial concept onto foundations you already know from Informatics and Information Systems Engineering:

| Concept You Already Know (Informatics / ISE) | How It Translates in FinSight BI & Financial Analytics |
| :--- | :--- |
| **3NF Relational Databases & ERDs** | **Dimensional Modeling (Star Schema)**: Instead of optimizing for transactional writes (`OLTP`), we intentionally denormalize dimensions to optimize for fast analytical reads (`OLAP`) and clean aggregation. |
| **Functions, Scope & Polymorphism** | **DAX Evaluation Context**: Understanding **Row Context** (iterating row-by-row) vs. **Filter Context** (dynamic table slicing from visuals/slicers) and how `CALCULATE()` modifies context. |
| **Unit Testing & Assertions** | **Data Quality Audits & Financial Reconciliation**: Writing SQL control-total checks (`SUM`, `COUNT`, orphan checks) to prove zero silent data bugs. |
| **Software Architecture & Separation of Concerns** | **Layered BI Architecture**: Keeping Raw Data, Cleaning (`staging`), Star Schema (`dw`), Semantic Model (`DAX`), and Presentation (`Power BI`) cleanly separated. |
| **UI/UX Design Systems & Grids** | **Enterprise BI Design System**: Visual hierarchy, tabular typography, WCAG contrast, and polarity-aware KPI signaling. |

---

## 2. Phase-by-Phase Skill Acquisition Plan

| Weeks | Project Phase | Core Skills You Will Master | Hands-On Practice Inside FinSight | Target Career Competency |
| :--- | :--- | :--- | :--- | :--- |
| **W1** | Phase 1: Business Discovery | **BI Consulting & Financial Literacy**: Reading a P&L (Revenue → COGS → Gross Profit → OpEx → EBIT → Net Profit), understanding `bps`, variance polarity, and business requirements gathering. | Review & approve the BRD, KPI Catalog, and Enterprise Bus Matrix. | Business Analyst / BI Consultant |
| **W2** | Phase 2: Data Research | **Data Assessment & Business Realism**: Evaluating real-world datasets, spotting financial inconsistencies, and designing realistic business rules & assumptions. | Score public datasets and co-approve the NEXORA GLOBAL data design. | Data Analyst |
| **W3–W4** | Phase 3: Data Cleaning & Quality | **6-Dimension Data Profiling + Excel Essentials**: Detecting nulls, duplicates, orphan keys, and type errors; using Excel PivotTables, `XLOOKUP`, `SUMIFS`, and control-total reconciliation sheets. | Execute the 6-dimension audit and reconcile raw-to-staging totals in Excel & SQL/Python. | Junior BI / Data Analyst |
| **W5–W6** | Phase 4: SQL & Data Warehouse | **Analytical PostgreSQL & Dimensional Modeling**: Writing DDL (`CREATE TABLE`, `NUMERIC(18,2)`, PK/FK constraints), modular CTEs (`WITH`), `JOIN` fan-out checks, `GROUP BY`, `CASE WHEN`, and **Window Functions** (`SUM() OVER`, `LAG()`, `RANK()`). | Build the entire NEXORA Star Schema and write 10+ analytical & reconciliation queries. | Data Analyst / BI Developer |
| **W7–W8** | Phase 5: Power BI Modeling | **Power Query (M) + Star Schema in Power BI + Core DAX**: Query folding, relationship cardinality (`1:*` single-direction), marking a Date Table, `SUM`, `DIVIDE`, `CALCULATE`, `ALL`/`ALLSELECTED`, `SAMEPERIODLASTYEAR`, `TOTALYTD`, and `SUMX`. | Build FinSight's semantic model and reconcile every single DAX measure against SQL. | Power BI / BI Analyst |
| **W9–W10** | Phase 6: Executive Dashboard | **Executive UX & Visual Hierarchy**: Wireframing, evaluating 3 design alternatives, applying Power BI JSON themes, KPI card engineering, edit interactions, slicer sync, and accessibility. | Choose and build the flagship FinSight Executive Dashboard in Power BI. | Power BI Design Specialist |
| **W11–W12** | Phase 7: Financial & Commercial BI | **FP&A Variance Analysis & Commercial Analytics**: P&L Matrix formatting (custom sort via `DimAccount[display_order]`), waterfall bridges, Pareto 80/20 DAX (`TOPN`), margin mix-shift analysis, and drill-through pages. | Build Financial Performance, Cost Control, Customer Concentration, and Product/Supplier pages. | Financial Data Analyst |
| **W13** | Phase 8: Forecasting & Scenarios | **Time-Series Forecasting & What-If Modeling**: Trend/seasonality decomposition, holdout backtesting (MAPE, WAPE, Bias) in Python, and Power BI **What-If Parameters** (`GENERATESERIES`) for dynamic scenario modeling. | Backtest forecasts and build interactive Best/Base/Worst Case financial sliders. | Senior-Track Financial Analyst |
| **W14** | Phase 9: Executive Reporting | **Business Insight Generation & Executive Writing**: Separating facts from hypotheses, quantifying driver shares, Pyramid Principle (Bottom Line Up Front), and CFO memo writing. | Draft NEXORA's Monthly Financial Report and Quarterly Business Review. | BI Consultant / Financial Analyst |
| **W15–W16** | Phases 10–11: QA & Portfolio | **Enterprise QA & Technical Storytelling**: End-to-end SQL ↔ Excel ↔ Power BI audit sign-off, GitHub documentation polish, and defending modeling/DAX decisions in job interviews. | Finalize QA audit and prepare your recruiter-ready portfolio & interview walkthrough. | Job-Ready Candidate |

---

## 3. Core Concepts We Will Demystify Together (With Albanian Explanations)

As we reach each milestone, we will pause to make sure you deeply understand these "interview-maker" concepts—never just copy-pasting code:

1. **Star Schema vs. 3NF** (*Pse në BI përdorim Star Schema dhe jo baza të normalizuara si në aplikacione?*)
2. **Grain & Fan-Out Trap** (*Çfarë është "grain" i një tabele dhe si të shmangim dyfishimin aksidental të të ardhurave në SQL `JOIN`?*)
3. **Ratio of Sums vs. Average of Ratios** (*Pse mesatarja e marzheve të produkteve është gabim matematikor në financë?*)
4. **DAX Filter Context vs. Row Context** (*Si funksionon `CALCULATE()` dhe pse DAX nuk është si Excel ose SQL?*)
5. **Budget vs. Actual Cross-Grain Modeling** (*Si krahasohen shitjet ditore me buxhetin mujor pa shtrembëruar të dhënat?*)
6. **Polarity & Basis Points (`bps`)** (*Pse shpenzimet nën buxhet janë jeshile/pozitive dhe pse marzhet maten me `bps`?*)
7. **MAPE vs. WAPE & Holdout Validation** (*Si ta vërtetojmë realisht sa i saktë është një parashikim financiar?*)

---

## 4. Recommended Learning Habits During the 16 Weeks

- **Ask "Why?" Freely**: Never approve a SQL query, DAX measure, or chart until you could explain it out loud in a job interview.
- **Type & Test Key Queries Yourself**: Even when we draft SQL or DAX together, inspect and run the validation checks yourself in PostgreSQL and Power BI so muscle memory builds naturally.
- **Keep a Personal Glossary**: Note every new financial/BI term you learn—by Week 16 you will speak fluently in both technical BI and corporate finance language.
