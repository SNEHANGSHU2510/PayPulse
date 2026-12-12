# PayPulse DAX measures

Rename the imported table to `Transactions`. In Power BI Desktop, choose **Modeling → New measure** and enter each definition separately. Select each rate measure and set its format to **Percentage** with two decimal places. Format the value measures as currency in INR with two decimals and counts as whole numbers.

| Measure | What it counts or calculates |
|---|---|
| Total Transactions | All initial attempts in the current date, method and city selection |
| Successful Transactions | Successful initial attempts |
| Failed Transactions | Failed initial attempts |
| Failure Rate | Initial failures divided by all initial attempts |
| Failed Payment Value | Initial failed amount in INR, including payments later recovered |
| Recovered Transactions | Failed attempts whose retry succeeded |
| Retried Transactions | Failed attempts with a retry outcome of Recovered or Retry failed |
| Retry Recovery Rate | Recovered divided by retried |
| Retry Outcome Count | Count by retry status. Use a visual filter for the two attempted outcomes |

```dax
Total Transactions = COUNTROWS(Transactions)
```

```dax
Successful Transactions =
CALCULATE([Total Transactions], Transactions[Status] = "Successful")
```

```dax
Failed Transactions =
CALCULATE([Total Transactions], Transactions[Status] = "Failed")
```

```dax
Failure Rate = DIVIDE([Failed Transactions], [Total Transactions], 0)
```

```dax
Failed Payment Value =
CALCULATE(SUM(Transactions[Amount]), Transactions[Status] = "Failed")
```

```dax
Recovered Transactions =
CALCULATE([Total Transactions], Transactions[Retry_Status] = "Recovered")
```

```dax
Retried Transactions =
CALCULATE(
    [Total Transactions],
    Transactions[Retry_Status] IN {"Recovered", "Retry failed"}
)
```

```dax
Retry Recovery Rate = DIVIDE([Recovered Transactions], [Retried Transactions], 0)
```

```dax
Retry Outcome Count = [Total Transactions]
```

`COUNTROWS` counts all rows visible in the current filter context. `CALCULATE` adjusts that context, for example by selecting failed rows while keeping the date, method and city filters. `SUM` adds the amounts in those rows. `DIVIDE` returns zero if the denominator is zero or blank. The retry bar uses the current category to count each outcome separately.

With all slicers cleared, check 10,000 attempts, 773 failures, a 7.73% failure rate, 335 recoveries and a 64.92% retry recovery rate.
