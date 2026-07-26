# Jar Growth Intern Assignment

Data analysis project for the Jar Growth Intern assignment. Analyzes e-commerce
order data across three dimensions: category profitability, target achievement,
and regional performance.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the full pipeline
python main.py
```

That's it. All outputs are generated in one pass.

## Folder Structure

```
jar-growth-intern-assignment/
├── data/                         # Input data files (.xlsx)
│   ├── List_of_Orders.xlsx       # 500 orders with dates, customers, locations
│   ├── Order_Details.xlsx        # 1,500 line items with amounts, profit, categories
│   └── Sales_target.xlsx         # 36 monthly targets across 3 categories
├── src/
│   ├── load_data.py              # Load + clean + validate all 3 files
│   ├── sales_profitability.py    # Q1 Part 1: Sales & Profitability by Category
│   ├── target_analysis.py        # Q1 Part 2: Target Achievement (Furniture)
│   ├── regional_analysis.py      # Q1 Part 3: Regional Performance
│   └── utils.py                  # Shared helpers (merge, formatting, etc.)
├── outputs/
│   ├── tables/                   # Summary tables as .csv
│   └── charts/                   # Charts as .png (150+ dpi)
├── report/
│   └── Jar_Assignment_Report.md  # Final written report
├── main.py                       # Runs entire pipeline end-to-end
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## Pipeline Stages

1. **Load & Clean** — Reads all three Excel files, parses dates, handles nulls
   and duplicates, logs everything cleaned/dropped.
2. **Q1 Part 1** — Merges orders with details, computes category and sub-category
   profitability metrics, generates bar charts.
3. **Q1 Part 2** — Filters to Furniture category, computes target vs actual
   by month, flags significant MoM fluctuations, generates dual-line chart.
4. **Q1 Part 3** — Identifies top 5 states by order volume, computes state and
   city-level metrics, generates bar charts.
5. **Report** — Auto-generates a markdown report with tables, chart references,
   and data-driven analysis.

## Key Design Decisions

- **No hardcoded file paths** — All paths flow from a `CONFIG` dict in `load_data.py`.
- **Format-agnostic** — Detects `.csv` or `.xlsx` automatically.
- **Idempotent** — Re-running `main.py` regenerates all outputs cleanly.
- **Console logging** — Each stage prints row counts, match rates, and key totals.
- **Graceful error handling** — Negative amounts kept (possible returns), nulls
  logged and dropped, duplicates deduplicated with logging.

## Requirements

- Python 3.11+
- pandas ≥ 2.0
- matplotlib ≥ 3.7
- openpyxl ≥ 3.1
