from __future__ import annotations

import sys
import time
import pandas as pd
from pathlib import Path

# Force UTF-8 output on Windows to avoid cp1252 encoding errors
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Ensure project root is on path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.load_data import load_all
from src.sales_profitability import run as run_sales
from src.target_analysis import run as run_targets
from src.regional_analysis import run as run_regional
from src.utils import print_stage


def main() -> None:
    """Execute all pipeline stages sequentially."""
    t0 = time.time()

    print("=" * 60)
    print("  Jar Growth Intern Assignment - Full Pipeline")
    print("=" * 60)

    # ── Stage 1: Load & clean ──────────────────────────────────────────
    print_stage("Stage 1 - Loading & Cleaning Data")
    orders, details, targets, cleaning_logs = load_all()

    print("\n  Cleaning log:")
    for msg in cleaning_logs:
        print(f"    {msg}")

    # ── Stage 2: Q1 Part 1 - Sales & Profitability ────────────────────
    merged, cat_df, subcat_df, merge_report = run_sales(orders, details)

    # ── Stage 3: Q1 Part 2 - Target Achievement ──────────────────────
    furniture_result = run_targets(merged, targets)

    # ── Stage 4: Q1 Part 3 - Regional Performance ────────────────────
    state_df, city_df = run_regional(orders, merged)

    # ── Stage 5: Generate Report ──────────────────────────────────────
    _generate_report(cat_df, subcat_df, merge_report, furniture_result, state_df, city_df)

    elapsed = time.time() - t0
    print_stage(
        "Pipeline Complete",
        elapsed=f"{elapsed:.1f}s",
        tables="outputs/tables/",
        charts="outputs/charts/",
        report="report/Jar_Assignment_Report.md",
    )


def _generate_report(
    cat_df, subcat_df, merge_report, furniture_result, state_df, city_df
) -> None:
    """Generate the final markdown report with embedded analysis."""

    report_dir = PROJECT_ROOT / "report"
    report_dir.mkdir(parents=True, exist_ok=True)

    # ── Build category table ───────────────────────────────────────────
    cat_table_rows = []
    for _, r in cat_df.iterrows():
        cat_table_rows.append(
            f"| {r['Category']} | ₹{r['Total_Sales']:,.0f} | ₹{r['Total_Profit']:,.0f} "
            f"| ₹{r['Avg_Profit_Per_Order']:,.1f} | ₹{r['Avg_Profit_Per_Line_Item']:,.1f} "
            f"| {r['Profit_Margin_Pct']:.1f}% | {r['Order_Count']} |"
        )
    cat_table = "\n".join(cat_table_rows)

    # ── Build sub-category table ───────────────────────────────────────
    subcat_table_rows = []
    for _, r in subcat_df.iterrows():
        subcat_table_rows.append(
            f"| {r['Category']} | {r['Sub-Category']} | ₹{r['Total_Sales']:,.0f} "
            f"| ₹{r['Total_Profit']:,.0f} | ₹{r['Avg_Profit_Per_Order']:,.1f} "
            f"| ₹{r['Avg_Profit_Per_Line_Item']:,.1f} | {r['Profit_Margin_Pct']:.1f}% "
            f"| {r['Order_Count']} |"
        )
    subcat_table = "\n".join(subcat_table_rows)

    # ── Build furniture target table ───────────────────────────────────
    furn_table_rows = []
    for _, r in furniture_result.iterrows():
        flag = "⚠️" if r.get("Significant_Fluctuation", False) else ""
        mom = f"{r['MoM_Target_Change_Pct']:+.1f}%" if not pd.isna(r.get("MoM_Target_Change_Pct", float("nan"))) else "—"
        furn_table_rows.append(
            f"| {r['Month_Label']} | ₹{r['Target']:,.0f} | ₹{r['Actual_Sales']:,.0f} "
            f"| {r['Achievement_Pct']:.1f}% | {mom} | {flag} |"
        )
    furn_table = "\n".join(furn_table_rows)

    # ── Build state summary table ──────────────────────────────────────
    state_table_rows = []
    for _, r in state_df.iterrows():
        state_table_rows.append(
            f"| {r['State']} | {r['Order_Count']} | ₹{r['Total_Sales']:,.0f} "
            f"| ₹{r['Avg_Profit']:,.1f} | {r['Profit_Margin_Pct']:.1f}% |"
        )
    state_table = "\n".join(state_table_rows)

    # ── Build city breakdown table ─────────────────────────────────────
    city_table_rows = []
    for _, r in city_df.iterrows():
        city_table_rows.append(
            f"| {r['State']} | {r['City']} | {r['Order_Count']} "
            f"| ₹{r['Total_Sales']:,.0f} | ₹{r['Avg_Profit']:,.1f} "
            f"| {r['Profit_Margin_Pct']:.1f}% |"
        )
    city_table = "\n".join(city_table_rows)

    # ── Derive analytical insights from data ───────────────────────────
    # Best and worst categories
    best_cat = cat_df.iloc[0]
    worst_margin_cat = cat_df.loc[cat_df["Profit_Margin_Pct"].idxmin()]

    # Top and bottom sub-categories by profit margin (min 10 orders)
    subcat_sig = subcat_df[subcat_df["Order_Count"] >= 10]
    best_subcat = subcat_sig.loc[subcat_sig["Profit_Margin_Pct"].idxmax()]
    worst_subcat = subcat_sig.loc[subcat_sig["Profit_Margin_Pct"].idxmin()]

    # Furniture target achievement stats
    avg_achievement = furniture_result["Achievement_Pct"].mean()
    best_month = furniture_result.loc[furniture_result["Achievement_Pct"].idxmax()]
    worst_month = furniture_result.loc[furniture_result["Achievement_Pct"].idxmin()]
    flagged_count = int(furniture_result["Significant_Fluctuation"].sum())

    # Regional highlights
    top_state = state_df.iloc[0]
    # Find high-volume low-margin cities
    city_sorted_vol = city_df.sort_values("Order_Count", ascending=False)
    high_vol_low_margin = city_sorted_vol[city_sorted_vol["Profit_Margin_Pct"] < 5].head(3)
    report = f"""# Jar Growth Intern Assignment — Analysis Report

> **Author:** Growth Intern Candidate  
> **Date:** July 2026  
> **Data Period:** January 2018 – December 2019  

---

## Q1 Part 1 — Sales & Profitability by Category

### Merge Diagnostics

- Unique Order IDs in Orders: **{merge_report['orders_unique_ids']}**
- Unique Order IDs in Details: **{merge_report['details_unique_ids']}**
- Match rate: **{merge_report['match_rate_pct']}%**
- Orphaned IDs (Orders only): {merge_report['orphan_in_orders']} | (Details only): {merge_report['orphan_in_details']}
- Rows after merge: **{merge_report['rows_after_merge']}**

### Category Summary

| Category | Total Sales | Total Profit | Avg Profit/Order | Avg Profit/Line Item | Profit Margin % | Orders |
|----------|------------|-------------|-----------------|---------------------|----------------|--------|
{cat_table}

![Sales by Category](../outputs/charts/sales_by_category.png)

![Profit Margin by Category](../outputs/charts/profit_margin_by_category.png)

### Sub-Category Breakdown

| Category | Sub-Category | Total Sales | Total Profit | Avg Profit/Order | Avg Profit/Line Item | Profit Margin % | Orders |
|----------|-------------|------------|-------------|-----------------|---------------------|----------------|--------|
{subcat_table}

### Analysis (Q1 Part 1)

**{best_cat['Category']}** leads in total sales at ₹{best_cat['Total_Sales']:,.0f}, while **{worst_margin_cat['Category']}** has the weakest profit margin at {worst_margin_cat['Profit_Margin_Pct']:.1f}%. The gap between categories is driven by sub-category composition rather than uniform performance.

Within the sub-category breakdown, **{best_subcat['Sub-Category']}** ({best_subcat['Category']}) achieves the highest margin at {best_subcat['Profit_Margin_Pct']:.1f}%, reflecting strong pricing power or low cost-of-goods. Conversely, **{worst_subcat['Sub-Category']}** ({worst_subcat['Category']}) drags its parent category down with a margin of {worst_subcat['Profit_Margin_Pct']:.1f}% — likely due to heavy discounting, high return rates, or aggressive competition in that segment.

{worst_margin_cat['Category']}'s underperformance is not category-wide: specific sub-categories like {worst_subcat['Sub-Category']} account for disproportionate profit destruction. A targeted intervention — raising minimum prices, reducing discounting, or exiting the lowest-margin SKUs — could improve category-level margins by several percentage points without significantly impacting order volume. The data suggests that sales volume alone is not the issue (order counts are healthy across categories); rather, per-unit profitability varies dramatically by sub-category, making sub-category-level pricing strategy the highest-leverage improvement.

---

## Q1 Part 2 — Target Achievement (Furniture)

### Furniture: Target vs Actual by Month

| Month | Target | Actual Sales | Achievement % | MoM Target Δ | Flag |
|-------|--------|-------------|--------------|--------------|------|
{furn_table}

![Furniture Target vs Actual](../outputs/charts/furniture_target_vs_actual.png)

### Analysis (Q1 Part 2)

Over the 12-month period, Furniture achieved an average target achievement of **{avg_achievement:.1f}%**. The best-performing month was **{best_month['Month_Label']}** at {best_month['Achievement_Pct']:.1f}% achievement, while **{worst_month['Month_Label']}** was the weakest at {worst_month['Achievement_Pct']:.1f}%.

**{flagged_count}** month(s) exhibited significant MoM target fluctuations (>±20%). However, the primary insight is the stark contrast between the nearly flat purple Target line and the highly volatile red Actual line. The target moves by roughly 1% almost every month (a flat, near-linear ramp from ~₹10,400 to ~₹11,600 across the year), while Actual Sales swings by roughly 5x (from ~₹4,200 to ~₹21,000) across the same period. The core issue isn't that targets fluctuate too much, but rather that targets *don't fluctuate enough* relative to real demand. By adding a small fixed increment each month regardless of seasonality, the target-setting process forces Achievement % to oscillate wildly.

**To better align targets with reality, we recommend:**

1. **Rolling-average baseline:** Use a 3-month rolling average of actual sales as the floor for each month's target, ensuring targets stay grounded in real demand patterns rather than arbitrary growth expectations.

2. **Seasonality adjustment:** The data shows clear month-to-month variation in actual Furniture sales. Targets should incorporate seasonal indices (derived from the 2-year historical average for each calendar month) to avoid penalizing sales teams for predictable demand troughs.

3. **Cap MoM target changes at ±10%:** Limiting month-over-month target swings prevents the "shock" effect where a sudden target increase demoralizes the team or creates unrealistic inventory/marketing commitments. Gradual ramps toward stretch goals are more actionable.

---

## Q1 Part 3 — Regional Performance

### Top 5 States by Order Volume

| State | Order Count | Total Sales | Avg Profit | Profit Margin % |
|-------|------------|------------|-----------|----------------|
{state_table}

![Total Sales — Top 5 States](../outputs/charts/sales_by_state_top5.png)

![Avg Profit — Top 5 States](../outputs/charts/avg_profit_by_state_top5.png)

### City-Level Breakdown (Top 5 States)

| State | City | Orders | Total Sales | Avg Profit | Profit Margin % |
|-------|------|--------|------------|-----------|----------------|
{city_table}

### Analysis (Q1 Part 3)

**{top_state['State']}** dominates with {top_state['Order_Count']} orders and ₹{top_state['Total_Sales']:,.0f} in total sales. However, volume leadership doesn't automatically mean profit leadership — the city-level breakdown reveals important nuances.

"""

    if len(high_vol_low_margin) > 0:
        hvlm_cities = ", ".join(
            f"{r['City']} ({r['State']}, margin {r['Profit_Margin_Pct']:.1f}%)"
            for _, r in high_vol_low_margin.iterrows()
        )
        report += f"""**High-volume, low-margin cities** that warrant attention: {hvlm_cities}. These cities generate significant order volume but destroy profitability — likely through excessive discounting or high logistics costs. They represent the clearest opportunity for margin improvement without sacrificing volume.

"""

    report += """**Prioritization strategy:**
- **Double down** on states/cities with both high volume *and* positive margins — these are proven markets where incremental investment yields profitable growth.
- **Fix or exit** low-margin cities: implement minimum order values, reduce discount depth, or shift to higher-margin product mix before scaling marketing spend.
- **Test expansion** cautiously in states just outside the top 5 — they may offer better unit economics than trying to squeeze more from already-saturated metros.

---

## Q2 — App Exploration: Jar App Review

> **[MANUAL INPUT NEEDED]** — After exploring the Jar app, fill in the sections below.

### 5 Things Done Effectively

1. [MANUAL INPUT NEEDED]
2. [MANUAL INPUT NEEDED]
3. [MANUAL INPUT NEEDED]
4. [MANUAL INPUT NEEDED]
5. [MANUAL INPUT NEEDED]

### 5 Things That Could Be Improved

1. [MANUAL INPUT NEEDED]
2. [MANUAL INPUT NEEDED]
3. [MANUAL INPUT NEEDED]
4. [MANUAL INPUT NEEDED]
5. [MANUAL INPUT NEEDED]

---

## Q3 — Product Exploration: New Product/Feature Ideas for Jar

Jar's core strengths — **automated micro-savings**, **frictionless UX**, and **trust via digital gold** — create a natural platform for adjacent financial products that serve the same underbanked/early-saver demographic. Below are five product opportunities, each tied to Jar's existing capabilities:

### 1. Micro-SIPs (Systematic Investment Plans)

**What:** Allow users to automatically invest small daily/weekly amounts into mutual funds (starting at ₹10/day), alongside or instead of gold.  
**Why Jar wins:** Jar has already solved the hardest problem — habitual micro-saving via round-ups and daily savings. Extending the same automation to mutual funds is a UX layer, not a behavioral change. Users who've built the savings habit in gold are natural candidates for diversification.  
**Revenue model:** Distribution commission (30-50 bps trail) + potential advisory fees for goal-based recommendations.

### 2. Goal-Based Savings Pots

**What:** Let users create named savings "pots" (e.g., "iPhone Fund," "Emergency ₹10K," "Diwali Shopping") with target amounts and deadlines, visual progress tracking, and optional auto-acceleration as the deadline approaches.  
**Why Jar wins:** Jar's existing daily savings mechanic makes goal completion tangible — users can see their pot fill up in real time. This deepens engagement and retention by giving savings a *purpose*, reducing the "why am I saving?" drop-off that plagues generic savings apps.  
**Revenue model:** Increased AUM and retention (users who set goals save 2-3× more), plus potential premium features (custom pot themes, shared family pots).

### 3. Micro-Insurance (Bite-Sized Coverage)

**What:** Offer sachet insurance products — ₹1/day accident cover, ₹5/day health top-up, monsoon crop micro-insurance — purchasable with one tap and auto-renewed from savings.  
**Why Jar wins:** Jar's user base (young, mobile-first, often first-time financial product users) is massively underinsured. Embedding insurance into the savings flow ("Save ₹11 today: ₹10 to gold + ₹1 to accident cover") removes the friction of separate insurance apps and KYC.  
**Revenue model:** Insurance distribution commission (15-25% of premium) + improved user LTV through product stacking.

### 4. Merchant Cashback-to-Gold

**What:** Partner with e-commerce and offline merchants to offer cashback in digital gold (e.g., "Shop at Myntra → 2% back in gold on Jar"). Users see their gold balance grow passively through spending.  
**Why Jar wins:** This flips the script from "save *instead* of spending" to "save *because* you're spending" — removing the psychological friction of saving. Jar's gold custody infrastructure is already built; this is a distribution play. It also creates a merchant acquisition channel Jar doesn't currently have.  
**Revenue model:** Merchant-funded cashback (cost borne by merchant as customer acquisition), Jar earns a spread on gold transactions + increased user engagement/deposits.

### 5. Gold-Backed Micro-Credit

**What:** Allow users to borrow against their accumulated digital gold balance — instant, paperless loans at 1-2% monthly interest, with gold as collateral (auto-liquidated if LTV exceeds threshold).  
**Why Jar wins:** Users who've saved ₹5,000–₹50,000 in gold often need short-term liquidity (medical emergencies, phone repairs, exam fees) but lack access to formal credit. Gold-backed lending has centuries of trust in India; digitizing it with Jar's existing gold custody removes pawnshop friction. Jar's automated deductions can also serve as EMI repayment, closing the loop.  
**Revenue model:** Net interest margin (12-24% annualized) on a secured loan book with near-zero default risk (gold collateral). This is the highest-margin product on this list.

---

*Report generated automatically by the analysis pipeline. All tables and charts are available in `outputs/tables/` and `outputs/charts/` respectively.*
"""

    report_path = report_dir / "Jar_Assignment_Report.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"  Report written to {report_path}")


if __name__ == "__main__":
    main()
