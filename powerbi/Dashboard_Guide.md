# Build the PayPulse report in Power BI Desktop

This is a single-page report. Use [Dashboard_Preview.png](Dashboard_Preview.png) as a layout reference. The included PNG is static. Build the interactive visuals in Power BI Desktop on Windows.

## 1. Import the data

1. Open a blank report, then choose **Home → Get Data → Text/CSV**.
2. Open [cleaned_transactions.csv](../data/cleaned_transactions.csv) and select **Transform Data**.
3. In Power Query, rename the query to **Transactions**. Set **Date** to Date, **Hour** to Whole Number and **Amount** to Fixed Decimal Number. Set all remaining columns to Text. The file uses ISO dates and a decimal point. If your regional settings parse decimals differently, use **Change Type → Using Locale** and select **English (India)**.
4. Choose **Close & Apply**. Create the measures in [DAX_Measures.md](DAX_Measures.md).
5. On the **View** ribbon, open the themes gallery and browse for [PayPulse_Theme.json](PayPulse_Theme.json). Use white panels, navy headings and teal highlights. Set the page to 16:9 and title it **PayPulse | Digital Payment Failure Analysis**.

## 2. Build and arrange the page

Below the title, add a **Slicer** for **Date** using the plain Date field and **Between** style. Add **Payment_Method** and **City** slicers in **Dropdown** style. Place the five cards across the next row.

| Card label | Measure |
|---|---|
| Total Transactions | Total Transactions |
| Successful Transactions | Successful Transactions |
| Failed Transactions | Failed Transactions |
| Failure Rate | Failure Rate |
| Failed Payment Value | Failed Payment Value |

Set the card display units to **None** so exact values appear. For the value card, use INR with two decimal places.

| Visual and position | Category | Value | Settings |
|---|---|---|---|
| Donut, middle left | Legend → Status | Total Transactions | Set Successful to teal and Failed to navy |
| Clustered column, middle center | X-axis → Payment_Method | Y-axis → Failure Rate | Sort by Failure Rate descending, start at 0% and show labels |
| Clustered bar, middle right | Y-axis → Failure_Reason | X-axis → Failed Transactions | Filter out Not applicable and sort by Failed Transactions descending |
| Line, lower left | X-axis → Hour | Y-axis → Failed Transactions | Use the hour itself as a category, sort ascending and label it Hour of day (IST) |
| Clustered bar, lower right | Y-axis → Retry_Status | X-axis → Retry Outcome Count | In Filters on this visual select only Recovered and Retry failed |

Add **Retried Transactions** and **Retry Recovery Rate** to the retry visual's tooltips if desired. Keep the slicers filtering all cards and charts. Optionally use **Format → Edit interactions** on the charts and set chart-to-chart and chart-to-card interactions to **None** so viewers use slicers to change report scope.

## 3. Verify behavior

1. Clear all slicers. The cards should display **10,000**, **9,227**, **773**, **7.73%** and **₹1,400,723.53** (digit grouping depends on locale).
2. Select **Net Banking**. Total Transactions should show **1,169** and Failed Transactions should show **133**, for **11.38%**.
3. Clear the method slicer and try a narrower date range or a city. Confirm the cards and plots update. Clear the selections again before saving **PayPulse.pbix** from Power BI Desktop.

Microsoft references [CSV import](https://learn.microsoft.com/power-query/connectors/text-csv), [DAX measures](https://learn.microsoft.com/power-bi/desktop-measures) and [report themes](https://learn.microsoft.com/power-bi/create-reports/desktop-report-themes).
