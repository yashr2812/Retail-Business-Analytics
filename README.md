# Retail Business Analytics — SQL, Python & Power BI

An end-to-end business analytics project on Maven Market's retail operations, combining **SQL Server** for data consolidation and querying, **Python** for statistical analysis and exploratory visualization, and **Power BI** for interactive executive dashboards. The project transforms two years (1997–1998) of raw transactional data into actionable business insights across sales, profitability, customers, products, stores, and returns.

## Objective

To build a complete analytics workflow — from raw retail transaction data to executive-ready insight — that supports data-driven decision-making across the key operational areas of a multi-region grocery retail business.

## Project Workflow

```
Raw CSV Data (Transactions, Products, Customers, Stores, Regions, Calendar, Returns)
        ↓
Data Cleaning & Validation
        ↓
SQL Database & Master Dataset
        ↓
Business Queries (SQL)
        ↓
Statistical Analysis (Python)
        ↓
Exploratory Visualization
        ↓
Power BI Dashboard Layer
        ↓
Business Insights & Recommendations
```

## Dataset

The analysis is built on Maven Market's retail dataset, covering:

| Dataset | Description |
|---|---|
| Transactions (1997 & 1998) | ~269,720 combined transaction line items |
| Products | ~1,560 products across 111 brands |
| Customers | ~10,281 registered customers |
| Stores | 24 stores across USA, Mexico, and Canada |
| Regions | Sales regions mapped to store locations |
| Calendar | Date dimension for time-based analysis |
| Returns | ~7,087 return records |

## Part 1 — SQL Analysis (MS SQL Server)

SQL Server was used to consolidate the raw yearly transaction files into unified views and to answer core business questions through structured querying.

**What was built:**
- Consolidated `Transactions`, `Sales_View`, `Customer_Sales_View`, `Store_Sales_View`, `Orders_View`, and `Returns_View` combining all source tables
- Executive KPI queries: total revenue, profit, orders, customers, products sold, average order value, profit margin, store and brand counts
- Same-store growth, return rate, repeat rate and customer segment queries
- Business-question-driven queries covering sales trends, top/bottom products and stores, customer rankings, regional performance, and returns analysis
- Advanced SQL using window functions (`RANK()`, `ROW_NUMBER()`), Pareto (80/20) analysis, and moving averages

**Key business questions answered:**
- How is the business performing from a sales perspective?
- Which products and brands drive sales and profitability?
- Who are our customers, and how do different segments contribute to the business?
- Which stores and regions are driving performance, and which need attention?
- What products are being returned, and what is their business impact?
- What patterns can be discovered using advanced SQL (ranking, cumulative trends, moving averages)?

## Part 2 — Python Analysis (Pandas, Matplotlib, Seaborn, Plotly)

Python was used to validate the SQL findings, explore the data statistically, and generate business-focused visualizations.

**What was built:**
- Data ingestion and merging of all seven source tables into a single master dataset (269,720 rows × 49 columns)
- Derived fields: `Sales` (quantity × retail price) and `Profit` ((retail price − cost) × quantity)
- Monthly and interactive (Plotly) sales trend analysis
- Top 10 products, stores, and brands by revenue
- Revenue-by-region analysis and profit distribution
- Pareto (80/20) revenue concentration analysis
- High-revenue vs. low-margin product analysis
- Region and store performance matrices (Revenue vs. Profit)
- Like-for-like store ranking and new-store vs existing-store growth
- Customer segmentation (Gold / Silver / Bronze by share of buyers)
- Return rate by product

## Part 3 — Power BI Dashboards

The SQL and Python findings were translated into six interactive Power BI dashboards for ongoing executive use.

1. **Sales Analysis**
   ![](https://github.com/yashr2812/Maven-Market-Analysis/blob/main/images/mavend_page-0001.jpg)
2. **Orders Overview**
   ![](https://github.com/yashr2812/Maven-Market-Analysis/blob/main/images/mavend_page-0002.jpg)
3. **Profit Analysis**
   ![](https://github.com/yashr2812/Maven-Market-Analysis/blob/main/images/mavend_page-0003.jpg)
4. **Returns Analysis**
   ![](https://github.com/yashr2812/Maven-Market-Analysis/blob/main/images/mavend_page-0004.jpg)
5. **Customer Insights**
   ![](https://github.com/yashr2812/Maven-Market-Analysis/blob/main/images/mavend_page-0005.jpg)
6. **Store Performance**
   ![](https://github.com/yashr2812/Maven-Market-Analysis/blob/main/images/mavend_page-0006.jpg)

### DAX measures

[`powerbi/measures.dax`](powerbi/measures.dax) defines 11 measures for this model, with the value each one should return:

| Measure | Expected value |
|---|---|
| Total Revenue | $1,764,546 |
| Profit Margin % | 59.7% |
| Orders | 58,381 |
| Average Order Value | $30.22 |
| Repeat Rate % | 86.1% |
| Return Rate % | 0.99% |
| Returned Retail Value | $17,432 |
| Revenue 1998 | $1,199,308 |
| Profit 1998 | $715,693 |
| Same-Store Growth % | 8.4% |
| New-Store Share of Growth % | 92.5% |

To add them, open the `.pbix` in Power BI Desktop, paste the file into DAX query view, run it, and click **Update model: Add new measure** above each measure.

## Key Business Insights

- **New stores drove the growth.** Revenue rose 112%, from ~$565K (1997) to ~$1.2M (1998). About 93% of the increase came from 11 stores with no 1997 sales. The 13 stores that traded in both years grew 8.4%.
- **Store rankings change on a like-for-like year.** Stores 13 and 17 lead on two-year totals only because they traded in both years. In 1998 they ranked 4th and 5th, behind Stores 12, 8 and 19, and Store 13's revenue fell 4.6%.
- **Store format matters most.** Deluxe Supermarkets averaged ~$84.6K in 1998 and Small Groceries ~$5K, so stores should be compared within the same format.
- **A fifth of buyers bring in most of the revenue.** The top 20% (Gold) generate 58% of revenue and place 17.7 orders each, against 2.5 for the bottom half (Bronze). 86% of buyers ordered more than once.
- **Returns are low and steady.** 8,289 units came back, or 0.99% of units sold, worth ~$17.4K at retail price. No product has a return rate above 3%.
- **Average order value is $30.22**, across about 4.6 line items per order.
- **Profit margin held at ~59.7%**, and Q4 was the strongest quarter in both years.
- **The North West is the largest region**, with 37% of 1998 revenue. Its 48% share of the two-year total is inflated, because no Mexican or Canadian store traded in 1997.
- **Revenue is spread widely across products**, with no small group of best sellers dominating.

### How the figures are defined

- **Order:** everything one customer bought in one store on one day, because the data has no order number.
- **Customer segments:** buyers ranked by two-year revenue. Gold is the top 20%, Silver the next 30% and Bronze the remaining 50%. These are not the loyalty card tiers.
- **Return rate:** units returned ÷ units sold, with each table totalled per product before joining.
- **Same-store growth:** 1998 vs 1997 revenue for the 13 stores that traded in both years.

## Key Features

- Clean, structured, multi-table data model joined across transactions, products, customers, stores, regions, and returns
- SQL views and business queries designed around real executive questions
- Python-based statistical validation, Pareto analysis, and segmentation
- Calculated columns in Power BI, plus a DAX measure library for same-store growth, return rate and repeat rate
- Timeline and trend-based visualizations across both fiscal years
- Slicers and filters (e.g., customer country) for interactive exploration
- A full business intelligence consulting report translating findings into executive recommendations

## Tools & Technologies Used

- **Microsoft SQL Server** – Data consolidation, views, and business querying
- **Python** (Pandas, NumPy, Matplotlib, Seaborn, Plotly) – Statistical analysis and visualization
- **Power BI Desktop** – Dashboard design and data modeling
- **DAX** – Custom calculations and filtering logic
- **Excel/CSV** – Source data preparation and initial exploration
- **Git/GitHub** – Version control and project collaboration

## Repository Structure

```
├── data/                  # Source CSV files (Transactions, Products, Customers, Stores, Regions, Calendar, Returns)
├── sql/                   # SQL scripts — views, KPI queries, business analysis queries
├── python/                # Jupyter notebook / analysis.ipynb — data prep, EDA, business analytics
├── powerbi/               # .pbix Power BI dashboard file and measures.dax
├── reports/               # Full business analytics report, plus SQL and Python outputs
├── images/                # Dashboard screenshots used in this README
└── README.md
```

## How to Use

1. Clone or download this repository.
2. **SQL:** In `sql/`, run `DataBase Creation`, `Table Creation`, `PK-FK Relation Building`, `Data Insertion(Bulk) - Local` (change the file paths to your `data/` folder first) and `View Creation`, in that order. Then run any analysis script. The load script clears the tables first, so it is safe to run again.
3. **Python:** Open the notebook from the `python/` folder and run the cells to reproduce the data merge, KPIs, and visualizations.
4. **Power BI:** Open the `.pbix` file in Power BI Desktop and use the slicers and visuals to explore the six core dashboard areas.
5. Refer to the `reports/` folder for the full written business analysis and executive recommendations.
6. Focus on 1997–1998 insights to identify trends, seasonality, and performance patterns across the business.

## Author

**Yash Raut**
