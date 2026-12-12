"""Generate the synthetic raw transaction CSV using a fixed random seed."""

from pathlib import Path

import numpy as np
import pandas as pd


def generate_data(project_folder):
    rng = np.random.default_rng(42)
    transaction_count = 10_000
    methods = ["UPI", "Debit Card", "Credit Card", "Net Banking", "Wallet"]
    reasons = [
        "Network issue", "Server timeout", "Insufficient balance",
        "Bank decline", "Authentication failure",
    ]

    payment_method = rng.choice(methods, transaction_count, p=[0.52, 0.15, 0.13, 0.12, 0.08])
    hour_weights = np.array([3, 2, 2, 2, 2, 3, 5, 8, 10, 12, 13, 14,
                             15, 14, 13, 13, 14, 16, 20, 23, 22, 17, 11, 6])
    hours = rng.choice(24, transaction_count, p=hour_weights / hour_weights.sum())
    dates = pd.Timestamp("2025-01-01") + pd.to_timedelta(
        rng.integers(0, 90, transaction_count), unit="D"
    )

    # Each method has a base failure chance and a typical payment size.
    base_failure = {"UPI": .055, "Debit Card": .067, "Credit Card": .073,
                    "Net Banking": .105, "Wallet": .052}
    typical_amount = {"UPI": 480, "Debit Card": 1100, "Credit Card": 2100,
                      "Net Banking": 3700, "Wallet": 320}
    payments = pd.Series(payment_method)
    peak_hour = np.isin(hours, [18, 19, 20, 21])
    failure_chance = payments.map(base_failure).to_numpy() + 0.035 * peak_hour
    failed = rng.random(transaction_count) < failure_chance
    amounts = rng.lognormal(np.log(payments.map(typical_amount)), 0.85).clip(10, 35_000).round(2)

    failure_reason = np.full(transaction_count, "Not applicable", dtype=object)
    failure_reason[failed] = rng.choice(reasons, failed.sum(), p=[.32, .26, .19, .13, .10])
    retry_status = np.full(transaction_count, "Not applicable", dtype=object)
    retry_status[failed] = "Not retried"

    # Simulate at most one retry per original transaction.
    technical_reason = np.isin(failure_reason, reasons[:2])
    retried = failed & (rng.random(transaction_count) < np.where(technical_reason, .80, .48))
    recovered = rng.random(transaction_count) < np.where(technical_reason, .78, .39)
    retry_status[retried & recovered] = "Recovered"
    retry_status[retried & ~recovered] = "Retry failed"

    transactions = pd.DataFrame({
        "Transaction_ID": [f"PP{number:05d}" for number in range(1, transaction_count + 1)],
        "Date": dates.strftime("%Y-%m-%d"),
        "Hour": hours,
        "Payment_Method": payment_method,
        "Bank": rng.choice(["Aster Field Bank", "Cobalt Grove Bank", "Juniper Bay Bank",
                            "Maple Crest Bank", "Silver Fern Bank"], transaction_count),
        "Amount": amounts,
        "Status": np.where(failed, "Failed", "Successful"),
        "Failure_Reason": failure_reason,
        "City": rng.choice(["Mumbai", "Delhi", "Bengaluru", "Kolkata", "Chennai",
                            "Hyderabad", "Pune", "Ahmedabad"], transaction_count,
                           p=[.19, .17, .17, .10, .11, .11, .09, .06]),
        "Retry_Status": retry_status,
    })
    transactions.loc[rng.choice(transaction_count, 18, replace=False), "City"] = None
    transactions.loc[rng.choice(transaction_count, 12, replace=False), "Bank"] = None
    duplicates = rng.choice(transactions.dropna().index, 24, replace=False)
    raw = pd.concat([transactions, transactions.loc[duplicates]], ignore_index=True)

    path = project_folder / "data" / "payment_transactions.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    raw.to_csv(path, index=False, float_format="%.2f")
    return raw


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    raw = generate_data(root)
    print(f"Saved {len(raw):,} raw rows with {raw['Transaction_ID'].nunique():,} unique IDs.")
