# PayPulse interview preparation

## 30-second introduction

> I built PayPulse to understand where digital payments fail and whether retries help. I generated and cleaned 10,000 synthetic payment transactions using Python, then calculated failure rates and built an Excel dashboard and a Power BI report kit. I found that Net Banking had the highest failure rate, and about 65% of attempted retries recovered.

## One-minute walkthrough

> I simulated 10,000 Indian digital payment attempts across five methods and added a few duplicates and blank fields to practise data cleaning. With pandas, I removed the duplicates, kept unknown cities and banks as Unknown, and checked that every cleaned transaction ID was unique. I compared failure rates by method and counted failures by reason and hour. Of 10,000 attempts, 773 initially failed. Net Banking had the highest failure rate at 11.38%, and 19:00 IST had the most failures. Separately, 335 of 516 retried payments recovered. I put these results in a formula-driven Excel dashboard and prepared the data, DAX and layout for building the interactive report in Power BI Desktop.

## 20 common questions

| # | Question | Simple answer |
|---:|---|---|
| 1 | What problem does PayPulse solve? | It shows where payments fail, how much payment value was affected, and how often a retry succeeded. |
| 2 | Why did you use synthetic data? | It let me practise with reproducible data, realistic fields and no customer records. |
| 3 | How did you make your dataset reproducible? | I used NumPy's `default_rng(42)` and fixed the dates, weights and probabilities in the script. |
| 4 | What does one row represent? | One original payment attempt. Its retry, if any, is recorded in the same row. |
| 5 | Why were there more raw rows than payment IDs? | There were 24 appended copies of existing rows, which gave 10,024 rows but 10,000 unique IDs. |
| 6 | How did you handle missing values? | I filled missing Bank and City with Unknown so those transactions still contributed to the totals. |
| 7 | What data types did you check? | Date was converted to a date, Hour to a whole number, and Amount to a numeric value. |
| 8 | How did you check your cleaned data? | I checked 10,000 rows and unique IDs, no missing values, valid hours and valid retry labels. |
| 9 | How did you calculate the failure rate? | I divided 773 initial failures by 10,000 initial attempts and got 7.73%. |
| 10 | What does `groupby()` do here? | It puts rows into groups such as payment method or hour, so I can count each group. |
| 11 | Which method failed most often by rate? | Net Banking, with 133 failures in 1,169 attempts, or 11.38%. |
| 12 | Why compare failure rates and counts? | Rates account for different volumes. UPI had more failures than Net Banking by count because it handled many more payments. |
| 13 | What was the most common failure reason? | Network issue, with 238 failures. |
| 14 | Which hour recorded the most failures? | The hour beginning at 19:00 IST, with 101. Volume may contribute to a high failure count. |
| 15 | What does initially failed payment value mean? | It sums the amounts of initial failures, including those that later recovered. It measures payment value affected at the first attempt. |
| 16 | How did you calculate retry recovery? | I divided 335 recovered by 516 actually retried. I got 64.92%. |
| 17 | What did Excel add? | A filterable transaction table, formula-based summaries and charts that reference those summaries. |
| 18 | What do DAX measures add? | The same KPI can recalculate under slicers for date, payment method and city. |
| 19 | What action would you suggest? | Review the Net Banking flow, monitor evening traffic and investigate network problems and timeouts first. |
| 20 | What is the biggest limitation? | The simulation creates the patterns. A real payment team would need actual data to validate these findings. |

## Explain the Python code

- `pd.read_csv()` loads rows and columns into a DataFrame. `isna().sum()` counts missing cells and `duplicated().sum()` counts extra copies.
- `drop_duplicates()` keeps one copy of each identical row. `fillna("Unknown")` preserves the rows with missing Bank or City.
- `pd.to_datetime()` and `pd.to_numeric()` convert values to the right types. `transactions[transactions["Status"].eq("Failed")]` selects only initial failures.
- `groupby("Payment_Method").size()` counts rows per method. I divide the failed count by the total for the same method. `sum()` adds amounts and `mean()` gives the average.
- `to_csv()` exports the clean data and Matplotlib builds the five plots from those summaries.

## Explain the Excel formulas

| Formula | Example in the workbook |
|---|---|
| COUNT | Counts the numeric Hour values to obtain total transactions. |
| COUNTIF | Counts the Status cells equal to Failed, or counts a retry outcome. |
| COUNTIFS | Counts rows with both a particular payment method and Failed status. |
| SUM and SUMIF | SUM adds all Amount values. SUMIF adds Amount only when Status is Failed. |
| AVERAGE | Calculates the mean original transaction amount. |
| IF and IFERROR | IF checks if a method has zero attempts. IFERROR returns zero if a rate calculation encounters division by zero. |

## Explain the Power BI report

Cards show headline KPIs. The donut shows the mix of successful and failed payments. Horizontal bars make reasons and retry outcomes easy to compare. Columns compare failure rates across methods. The line chart shows hourly failure counts. The date, method and city slicers change the data available to each visual.

`COUNTROWS` counts transactions, `CALCULATE` applies a condition such as Failed, `SUM` adds the amount, and `DIVIDE` safely calculates rates. The [DAX measures](powerbi/DAX_Measures.md) and [setup guide](powerbi/Dashboard_Guide.md) explain how to reproduce the interactive report.

## Challenges and how I handled them

- Duplicate rows inflated the raw counts. I removed exact copies and verified the final row count and unique ID count.
- A recovered payment still failed initially. I kept original status and retry result in separate fields to preserve both views.
- Payment methods had different traffic. I compared percentages using each method's own attempt count.

## ATS-friendly CV bullets

- Generated and cleaned 10,000 synthetic digital payment transactions using Python, pandas and NumPy, validating unique IDs and handling duplicates and missing values.
- Analysed failure rates and retry recovery across five payment methods, visualised results with Matplotlib, and built a formula-driven Excel dashboard.
- Prepared a Power BI report kit with a cleaned dataset, DAX measures, report layout and slicer instructions for tracking failed payment value and recovery.
