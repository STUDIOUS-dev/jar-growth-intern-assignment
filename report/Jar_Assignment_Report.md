# Jar Growth Intern Assignment — Analysis Report

> **Author:** Growth Intern Candidate  
> **Date:** July 2026  
> **Data Period:** January 2018 – December 2019  

---

## Q1 Part 1 — Sales & Profitability by Category

### Merge Diagnostics

- Unique Order IDs in Orders: **500**
- Unique Order IDs in Details: **500**
- Match rate: **100.0%**
- Orphaned IDs (Orders only): 0 | (Details only): 0
- Rows after merge: **1500**

### Category Summary

| Category | Total Sales | Total Profit | Avg Profit/Order | Avg Profit/Line Item | Profit Margin % | Orders |
|----------|------------|-------------|-----------------|---------------------|----------------|--------|
| Electronics | ₹165,267 | ₹10,494 | ₹51.4 | ₹34.1 | 6.3% | 204 |
| Clothing | ₹139,054 | ₹11,163 | ₹28.4 | ₹11.8 | 8.0% | 393 |
| Furniture | ₹127,181 | ₹2,298 | ₹12.4 | ₹9.5 | 1.8% | 186 |

![Sales by Category](../outputs/charts/sales_by_category.png)

![Profit Margin by Category](../outputs/charts/profit_margin_by_category.png)

### Sub-Category Breakdown

| Category | Sub-Category | Total Sales | Total Profit | Avg Profit/Order | Avg Profit/Line Item | Profit Margin % | Orders |
|----------|-------------|------------|-------------|-----------------|---------------------|----------------|--------|
| Clothing | Saree | ₹53,511 | ₹352 | ₹2.3 | ₹1.7 | 0.7% | 156 |
| Clothing | Trousers | ₹30,039 | ₹2,847 | ₹76.9 | ₹73.0 | 9.5% | 37 |
| Clothing | Stole | ₹18,546 | ₹2,559 | ₹16.3 | ₹13.3 | 13.8% | 157 |
| Clothing | Hankerchief | ₹14,608 | ₹2,098 | ₹15.2 | ₹10.6 | 14.4% | 138 |
| Clothing | Shirt | ₹7,555 | ₹1,131 | ₹17.1 | ₹16.4 | 15.0% | 66 |
| Clothing | T-shirt | ₹7,382 | ₹1,500 | ₹21.4 | ₹19.5 | 20.3% | 70 |
| Clothing | Kurti | ₹3,361 | ₹181 | ₹4.4 | ₹3.9 | 5.4% | 41 |
| Clothing | Leggings | ₹2,106 | ₹260 | ₹5.3 | ₹4.9 | 12.3% | 49 |
| Clothing | Skirt | ₹1,946 | ₹235 | ₹4.2 | ₹3.7 | 12.1% | 56 |
| Electronics | Printers | ₹58,252 | ₹5,964 | ₹89.0 | ₹80.6 | 10.2% | 67 |
| Electronics | Phones | ₹46,119 | ₹2,207 | ₹31.1 | ₹26.6 | 4.8% | 71 |
| Electronics | Electronic Games | ₹39,168 | ₹-1,236 | ₹-16.9 | ₹-15.6 | -3.2% | 73 |
| Electronics | Accessories | ₹21,728 | ₹3,559 | ₹54.8 | ₹49.4 | 16.4% | 65 |
| Furniture | Bookcases | ₹56,861 | ₹4,888 | ₹67.9 | ₹61.9 | 8.6% | 72 |
| Furniture | Chairs | ₹34,222 | ₹577 | ₹9.0 | ₹7.8 | 1.7% | 64 |
| Furniture | Tables | ₹22,614 | ₹-4,011 | ₹-250.7 | ₹-235.9 | -17.7% | 16 |
| Furniture | Furnishings | ₹13,484 | ₹844 | ₹12.8 | ₹11.6 | 6.3% | 66 |

### Analysis (Q1 Part 1)

**Electronics** leads in total sales at ₹165,267, while **Furniture** has the weakest profit margin at 1.8%. The gap between categories is driven by sub-category composition rather than uniform performance.

Within the sub-category breakdown, **T-shirt** (Clothing) achieves the highest margin at 20.3%, reflecting strong pricing power or low cost-of-goods. Conversely, **Tables** (Furniture) drags its parent category down with a margin of -17.7% — likely due to heavy discounting, high return rates, or aggressive competition in that segment.

Furniture's underperformance is not category-wide: specific sub-categories like Tables account for disproportionate profit destruction. A targeted intervention — raising minimum prices, reducing discounting, or exiting the lowest-margin SKUs — could improve category-level margins by several percentage points without significantly impacting order volume. The data suggests that sales volume alone is not the issue (order counts are healthy across categories); rather, per-unit profitability varies dramatically by sub-category, making sub-category-level pricing strategy the highest-leverage improvement.

---

## Q1 Part 2 — Target Achievement (Furniture)

### Furniture: Target vs Actual by Month

| Month | Target | Actual Sales | Achievement % | MoM Target Δ | Flag |
|-------|--------|-------------|--------------|--------------|------|
| Jan | ₹11,500 | ₹21,000 | 182.6% | — |  |
| Feb | ₹11,600 | ₹5,835 | 50.3% | +0.9% |  |
| Mar | ₹11,800 | ₹10,711 | 90.8% | +1.7% |  |
| Apr | ₹10,400 | ₹14,268 | 137.2% | -11.9% |  |
| May | ₹10,500 | ₹5,948 | 56.6% | +1.0% |  |
| Jun | ₹10,600 | ₹4,219 | 39.8% | +1.0% |  |
| Jul | ₹10,800 | ₹6,743 | 62.4% | +1.9% |  |
| Aug | ₹10,900 | ₹18,085 | 165.9% | +0.9% |  |
| Sep | ₹11,000 | ₹7,999 | 72.7% | +0.9% |  |
| Oct | ₹11,100 | ₹13,279 | 119.6% | +0.9% |  |
| Nov | ₹11,300 | ₹12,886 | 114.0% | +1.8% |  |
| Dec | ₹11,400 | ₹6,208 | 54.5% | +0.9% |  |

![Furniture Target vs Actual](../outputs/charts/furniture_target_vs_actual.png)

### Analysis (Q1 Part 2)

Over the 12-month period, Furniture achieved an average target achievement of **95.5%**. The best-performing month was **Jan** at 182.6% achievement, while **Jun** was the weakest at 39.8%.

**0** month(s) exhibited significant MoM target fluctuations (>±20%). However, the primary insight is the stark contrast between the nearly flat purple Target line and the highly volatile red Actual line. The target moves by roughly 1% almost every month (a flat, near-linear ramp from ~₹10,400 to ~₹11,600 across the year), while Actual Sales swings by roughly 5x (from ~₹4,200 to ~₹21,000) across the same period. The core issue isn't that targets fluctuate too much, but rather that targets *don't fluctuate enough* relative to real demand. By adding a small fixed increment each month regardless of seasonality, the target-setting process forces Achievement % to oscillate wildly.

**To better align targets with reality, we recommend:**

1. **Rolling-average baseline:** Use a 3-month rolling average of actual sales as the floor for each month's target, ensuring targets stay grounded in real demand patterns rather than arbitrary growth expectations.

2. **Seasonality adjustment:** The data shows clear month-to-month variation in actual Furniture sales. Targets should incorporate seasonal indices (derived from the 2-year historical average for each calendar month) to avoid penalizing sales teams for predictable demand troughs.

3. **Cap MoM target changes at ±10%:** Limiting month-over-month target swings prevents the "shock" effect where a sudden target increase demoralizes the team or creates unrealistic inventory/marketing commitments. Gradual ramps toward stretch goals are more actionable.

---

## Q1 Part 3 — Regional Performance

### Top 5 States by Order Volume

| State | Order Count | Total Sales | Avg Profit | Profit Margin % |
|-------|------------|------------|-----------|----------------|
| Madhya Pradesh | 101 | ₹105,140 | ₹16.3 | 5.3% |
| Maharashtra | 90 | ₹95,348 | ₹21.3 | 6.5% |
| Rajasthan | 32 | ₹21,149 | ₹17.0 | 5.9% |
| Gujarat | 27 | ₹21,058 | ₹5.3 | 2.2% |
| Punjab | 25 | ₹16,786 | ₹-10.2 | -3.6% |

![Total Sales — Top 5 States](../outputs/charts/sales_by_state_top5.png)

![Avg Profit — Top 5 States](../outputs/charts/avg_profit_by_state_top5.png)

### City-Level Breakdown (Top 5 States)

| State | City | Orders | Total Sales | Avg Profit | Profit Margin % |
|-------|------|--------|------------|-----------|----------------|
| Gujarat | Ahmedabad | 17 | ₹14,230 | ₹-14.2 | -6.2% |
| Gujarat | Surat | 10 | ₹6,828 | ₹53.8 | 19.7% |
| Madhya Pradesh | Indore | 76 | ₹79,069 | ₹15.6 | 5.3% |
| Madhya Pradesh | Bhopal | 22 | ₹23,583 | ₹13.2 | 3.7% |
| Madhya Pradesh | Delhi | 3 | ₹2,488 | ₹74.4 | 20.9% |
| Maharashtra | Mumbai | 68 | ₹61,867 | ₹7.9 | 2.6% |
| Maharashtra | Pune | 22 | ₹33,481 | ₹54.7 | 13.6% |
| Punjab | Chandigarh | 16 | ₹12,279 | ₹-25.6 | -9.4% |
| Punjab | Amritsar | 9 | ₹4,507 | ₹36.3 | 12.1% |
| Rajasthan | Jaipur | 19 | ₹10,076 | ₹-17.1 | -7.5% |
| Rajasthan | Udaipur | 13 | ₹11,073 | ₹67.0 | 18.1% |

### Analysis (Q1 Part 3)

**Madhya Pradesh** dominates with 101 orders and ₹105,140 in total sales. However, volume leadership doesn't automatically mean profit leadership — the city-level breakdown reveals important nuances.

**High-volume, low-margin cities** that warrant attention: Mumbai (Maharashtra, margin 2.6%), Bhopal (Madhya Pradesh, margin 3.7%), Jaipur (Rajasthan, margin -7.5%). These cities generate significant order volume but destroy profitability — likely through excessive discounting or high logistics costs. They represent the clearest opportunity for margin improvement without sacrificing volume.

**Prioritization strategy:**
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
