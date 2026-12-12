# PayPulse – Digital Payment Failure Analysis

PayPulse follows **10,000 synthetic Indian digital payments** from their initial outcome to any retry. The project answers where payments fail, how much payment value is affected, and how often a retry succeeds.

**[Download the interactive Power BI report](powerbi/PayPulse.pbix)** and open it in Power BI Desktop.

![PayPulse dashboard preview with five KPIs and charts](powerbi/Dashboard_Preview.png)

## Business problem

A payment team needs to know which methods and hours to investigate. PayPulse compares failure rates across methods, identifies common reasons, and tracks the share of attempted retries that succeed.

## Key findings

| Metric | Result |
|---|---:|
| Initial attempts | 10,000 |
| Initially successful | 9,227 (92.27%) |
| Initially failed | 773 (7.73%) |
| Total attempted amount | ₹16,040,182.19 |
| Initially failed amount | ₹1,400,723.53 |
| Recovered after a retry | 335 of 516 retried (64.92%) |

**Net Banking** had the highest failure rate at **11.38%**. **Network issue** was the most frequent reason (**238 failures**). **19:00–19:59 IST** had the most failures (**101**). Review Net Banking reliability, monitor 18:00–22:00 IST, and prioritize retries for temporary issues. See [Business Insights](Business_Insights.md) for the analysis and recommendations.

## Data and workflow

The [raw CSV](data/payment_transactions.csv) covers January–March 2025 with **10,024 rows**, including 24 copies and 30 missing Bank or City cells. The [cleaned CSV](data/cleaned_transactions.csv) contains 10,000 unique transactions.

| Fields | Meaning |
|---|---|
| Transaction_ID, Date, Hour | Unique original payment ID, date and hour in IST (0–23) |
| Payment_Method, Bank, City | UPI, debit card, credit card, net banking or wallet, with fictional bank and simulated city |
| Amount, Status, Failure_Reason | Original amount in INR, initial outcome and reason when failed |
| Retry_Status | Recovered, Retry failed, Not retried, or Not applicable for an initial success |

**Workflow** · Generate with NumPy → clean and group with pandas → chart with Matplotlib → review formula-driven summaries in Excel → build the interactive report in Power BI.

Every row is simulated using a fixed seed. The results reflect the simulation settings. Initially failed payment value includes payments that later recovered.

## Run and explore

With Python 3.11 or newer, run from the repository root:

```bash
python -m pip install -r requirements.txt
python python/generate_data.py
python python/payment_analysis.py
python -m jupyterlab
```

- Open [PayPulse_Analysis.ipynb](notebooks/PayPulse_Analysis.ipynb) in JupyterLab and select **Run All Cells** to follow the analysis step by step.
- Open [PayPulse_Analysis.xlsx](excel/PayPulse_Analysis.xlsx) in Excel. It contains four worksheets, a filterable transaction table and a formula-driven dashboard.
- To create a manual pivot table, select a cell in the **Payments** table and choose **Insert → PivotTable → New Worksheet**. Put **Payment_Method** in Rows, **Status** in Columns, and **Transaction_ID** in Values. Set Values to **Count**, then use **Show Values As → % of Row Total** to compare the failed share by method.
- Open [PayPulse.pbix](powerbi/PayPulse.pbix) in Power BI Desktop to explore the report with date, payment method and city slicers. The file includes the imported synthetic data. To refresh from your own copy, point its CSV source to [cleaned_transactions.csv](data/cleaned_transactions.csv). Use the [Dashboard Guide](powerbi/Dashboard_Guide.md) and [DAX measures](powerbi/DAX_Measures.md) to rebuild or review the report.
- Review [Interview Preparation](Interview_Preparation.md) for the project walkthrough and CV bullets.
