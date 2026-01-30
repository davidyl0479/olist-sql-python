# Olist AI Analyst: Autonomous Strategic Auditing

## Project Overview
This project shows how I build complete data systems, mixing **SQL** for hard analysis, **Python** for automation, and **AI** to tell the story.

The workflow is simple:
1.  **My Analysis (The Hard Numbers)**: I use code to crunch the numbers, find trends, and create charts.
2.  **AI Reporting (The Story)**: The AI takes my charts and data (without touching the raw database) and writes a business report like a human consultant would.

This shows I can handle:

*   **SQL & Data Modeling**: Designing a normalized PostgreSQL schema and writing complex analytical queries (Cohorts, RFM, Rolling Averages).
*   **Python Analysis & Visualization**: Using Pandas and Seaborn to transform database outputs into clear, trend-revealing visualizations.
*   **Automation Scripting**: Orchestrating the entire ETL and reporting workflow with modular Python scripts.
*   **AI Integration**: Implementing OpenAI's API to programmatically interpret the analysis results and generate narrative insights, bridging the gap between quantitative metrics and qualitative strategy.

---

## Phase 1: Getting the Data Ready

### The Raw Material
The foundation of this project is the Olist dataset, a comprehensive collection of anonymized orders made at multiple marketplaces in Brazil.

*   **Source**: [Brazilian E-Commerce Public Dataset by Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
*   **Format**: Raw CSV files.
*   **Location**: All raw data is stored in the `data/` directory.

### Structuring the Data
To enable complex analysis, I transformed the raw CSV files into a structured relational database using **PostgreSQL**.

*   **Database Design**: I organized the data into connected tables (like orders, customers, and payments) so it's easy to query.
*   **Loading**: I used efficient commands to load the data quickly.
*   **Quality Checks**: I wrote scripts to make sure the data makes sense (e.g., no negative prices, dates are correct) right after loading.

---

## Phase 2: SQL-Based Data Analysis

With the data structured in PostgreSQL, I developed a suite of analytical queries located in the `queries/` folder. These scripts transform raw data into meaningful business metrics and serve as the foundation for the automated reports.

The analysis covers several key areas:

*   **Revenue & Growth Metrics**:
    *   `01_monthly_revenue.sql`: Calculates total revenue per month.
    *   `02_rolling_revenue.sql`: Computes a 3-month moving average of revenue to smooth out volatility and identify trends.

*   **Customer Behavior & Segmentation**:
    *   `05_rfm_segmentation.sql`: Implements RFM (Recency, Frequency, Monetary) analysis to segment customers into behavioral groups like 'Loyal Active User' and 'Churned'.
    *   `04_cohort_analysis.sql`: Tracks user retention over time by grouping customers based on their first purchase month.
    *   `06_monthly_churn.sql`: Calculates the monthly churn rate, a critical indicator of customer base health.

*   **Geographic & Operational Analysis**:
    *   `00_customers_by_state.sql` & `00_revenue_by_iregion.sql`: Analyze the geographic distribution of customers and revenue, with a specific focus on high-density regions within São Paulo.
    *   `00_ordervalue_and_payment.sql`: A data integrity query that reconciles order totals with payment totals to identify discrepancies.

---

## Phase 3: Python Visualization & Data Export

I wrote Python scripts in the `analysis/` folder to run those SQL queries and turn the results into charts.

### 1. Orchestration & KPI Calculation
*   **Dynamic SQL Execution**: Python scripts use **SQLAlchemy** to load queries from the `queries/` folder at runtime, ensuring the analysis always reflects the latest schema changes.
*   **Business Logic**: The `business_kpis.py` script calculates high-level metrics (Total GMV, AOV, Freight Share) in Python to ensure precision before passing them to the reporting engine.

### 2. Advanced Visualization
I used **Matplotlib**, **Seaborn**, and **GeoPandas** to create specific visual assets:
*   **Geospatial Intelligence**:
    *   Integrated with the **IBGE API** to fetch real-time geographic boundaries for São Paulo's intermediate regions.
    *   Created custom bubble maps (`00_customers_map.py`) with offset logic to visualize high-density clusters without overlapping data points.
*   **Customer Retention**: Generated heatmaps for Cohort Analysis to visually track user retention decay over 12 months.
*   **Segmentation**: Visualized RFM segments using boxplots to show the distribution of monetary value across "Loyal", "Churned", and "Standard" user groups.

### 3. The "Dual-Output" Strategy for AI
To enable the LLM to write accurate reports, every analysis script produces two distinct outputs, all stored in the `output/` directory:
1.  **Visual (PNG)**: High-resolution charts and graphs for the human reader (e.g., `00_customers_map.png`, `01_monthly_revenue.png`).
2.  **Semantic (JSON)**: Structured data files containing the raw numbers and *metadata context* (e.g., `00_business_basic_kpis.json`).
    *   *Example*: When exporting retention rates, I include metadata explaining that "0.05" equals "5%", preventing hallucination by the AI.

---

## Phase 4: The AI Analyst

The final step is where the AI comes in. It acts like a business analyst, looking at the charts and data I produced to write a strategy report.

### 1. Writing the Report (`content_builder.py`)
*   **Model**: **GPT-5-mini**
*   **How it works**: This script looks at the `output/` directory, matches the data with the right charts, and sends them to the AI.
*   **Style Transfer**: Uses `templates/dummy_report.md` (an AI-generated baseline) as a "Style Guide". This ensures the final output follows a specific corporate structure (Executive Overview → Analysis → Recommendations).
*   **Reading Charts**: The AI looks at the charts and reads the data files to explain *why* sales are up or down.
*   **Outputs**: Generates the raw analysis in `draft_report.md` and a `construction_log.txt` that provides an audit trail of the AI's reasoning and data uncertainty flags.

### 2. Multi-Format Publishing
Once the core analysis is generated as Markdown (`draft_report.md`), two specialized scripts transform it into client-ready formats:
*   **The "Beautiful" Report (`html_styler.py`)**: Uses **GPT-5-mini** to convert the markdown into a clean, readable HTML document (`final_report.html`) with embedded images.
*   **The Interactive Dashboard (`dashboard_builder.py`)**: Uses **GPT-5.2** to build a fancy, interactive dashboard layout (`dashboard_report.html`).

Both scripts handle **Asset Embedding** by converting local PNGs into Base64 strings, creating single portable HTML files that require no external dependencies.
