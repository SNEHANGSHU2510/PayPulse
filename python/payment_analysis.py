"""Clean the raw CSV, calculate KPIs, and export charts and reporting files."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd

from excel_report import export_excel


NAVY = "#122744"
TEAL = "#087E82"
LIGHT = "#DBECEE"

def clean_data(raw):
    transactions = raw.drop_duplicates().copy()
    transactions[["City", "Bank"]] = transactions[["City", "Bank"]].fillna("Unknown")
    transactions["Date"] = pd.to_datetime(transactions["Date"], format="%Y-%m-%d")
    transactions["Hour"] = pd.to_numeric(transactions["Hour"]).astype("int64")
    transactions["Amount"] = pd.to_numeric(transactions["Amount"]).round(2)

    if (len(transactions) != 10_000 or not transactions["Transaction_ID"].is_unique
            or transactions.isna().any().any()
            or not transactions["Hour"].between(0, 23).all()
            or not transactions["Amount"].gt(0).all()
            or not transactions["Status"].isin(["Successful", "Failed"]).all()):
        raise ValueError("Check transaction IDs, missing values, hours, amounts and status.")

    failed = transactions["Status"].eq("Failed")
    if (not transactions.loc[failed, "Retry_Status"].isin(
            ["Recovered", "Retry failed", "Not retried"]).all()
            or not transactions.loc[~failed, "Retry_Status"].eq("Not applicable").all()
            or not transactions["Failure_Reason"].eq("Not applicable").eq(~failed).all()):
        raise ValueError("Check the failure reasons and retry outcomes.")
    return transactions


def summarize(transactions):
    failed = transactions[transactions["Status"].eq("Failed")]
    retried = failed[failed["Retry_Status"].isin(["Recovered", "Retry failed"])]
    recovered = retried[retried["Retry_Status"].eq("Recovered")]
    total = len(transactions)
    kpis = {
        "Total Transactions": total,
        "Successful Transactions": total - len(failed),
        "Failed Transactions": len(failed),
        "Payment Success Rate": (total - len(failed)) / total,
        "Payment Failure Rate": len(failed) / total,
        "Total Attempted Payment Amount": transactions["Amount"].sum(),
        "Initially Failed Payment Amount": failed["Amount"].sum(),
        "Recovered Transactions": len(recovered),
        "Retry Recovery Rate": len(recovered) / len(retried) if len(retried) else 0,
        "Retried Transactions": len(retried),
        "Average Transaction Amount": transactions["Amount"].mean(),
    }

    # Use all attempts in each group as the denominator.
    method_summary = transactions.groupby("Payment_Method").size().to_frame("Attempts")
    method_summary["Failures"] = failed.groupby("Payment_Method").size().reindex(
        method_summary.index, fill_value=0
    )
    method_summary["Failure Rate"] = method_summary["Failures"] / method_summary["Attempts"]
    method_summary = method_summary.sort_values("Failure Rate", ascending=False)
    reasons = failed.groupby("Failure_Reason").size().sort_values(ascending=False)
    hourly = failed.groupby("Hour").size().reindex(range(24), fill_value=0)
    retries = retried.groupby("Retry_Status").size().reindex(
        ["Recovered", "Retry failed"], fill_value=0
    )
    return kpis, method_summary, reasons, hourly, retries


def draw_chart(ax, chart, kpis, methods, reasons, hourly, retries):
    if chart == "status":
        counts = [kpis["Successful Transactions"], kpis["Failed Transactions"]]
        ax.pie(counts, labels=["Successful", "Failed"], colors=[TEAL, NAVY],
               startangle=95, wedgeprops={"width": .26, "edgecolor": "white"})
        ax.text(0, 0.06, f"{sum(counts):,}", ha="center", fontsize=15, weight="bold", color=NAVY)
        ax.text(0, -.18, "initial attempts", ha="center", fontsize=8, color=NAVY)
    elif chart == "methods":
        colors = [TEAL] + [NAVY] * (len(methods) - 1)
        bars = ax.bar(methods.index, methods["Failure Rate"], color=colors)
        ax.bar_label(bars, labels=[f"{rate:.1%}" for rate in methods["Failure Rate"]],
                     padding=3, fontsize=9)
        ax.set_ylim(0, methods["Failure Rate"].max() * 1.28)
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.tick_params(axis="x", labelsize=8, rotation=15)
    elif chart == "reasons":
        bars = ax.barh(reasons.index[::-1], reasons.values[::-1], color=NAVY)
        ax.bar_label(bars, padding=4, fontsize=9)
        ax.set_xlim(0, reasons.max() * 1.2)
        ax.tick_params(axis="y", labelsize=9)
    elif chart == "hourly":
        ax.plot(hourly.index, hourly, color=TEAL, linewidth=2, marker="o", markersize=3)
        ax.set_xticks(range(0, 24, 3))
        ax.set_ylim(bottom=0)
        ax.set_xlabel("Hour of day (IST)", fontsize=9)
    elif chart == "retries":
        bars = ax.barh(retries.index[::-1], retries.values[::-1], color=[NAVY, TEAL])
        ax.bar_label(bars, padding=4, fontsize=9)
        ax.set_xlim(0, retries.max() * 1.23)
    if chart != "status":
        ax.set_axisbelow(True)
        ax.grid(axis="x" if chart in ["reasons", "retries"] else "y",
                color=LIGHT, linewidth=.8)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(length=0, colors=NAVY)


def export_charts(project_folder, transactions, kpis, methods, reasons, hourly, retries):
    charts_folder = project_folder / "charts"
    charts_folder.mkdir(exist_ok=True)
    (project_folder / "powerbi").mkdir(exist_ok=True)
    charts = [
        ("status", "Initial payment outcomes", "01_payment_outcomes.png"),
        ("methods", "Failure rate by payment method", "02_failure_rate_by_method.png"),
        ("reasons", "Most common failure reasons", "03_failure_reasons.png"),
        ("hourly", "Initial failures by hour", "04_hourly_failures.png"),
        ("retries", "Outcomes of attempted retries", "05_retry_outcomes.png"),
    ]

    for chart, title, filename in charts:
        fig, ax = plt.subplots(figsize=(7, 3.4), layout="constrained")
        draw_chart(ax, chart, kpis, methods, reasons, hourly, retries)
        ax.set_title(title, color=NAVY, loc="left", weight="bold")
        fig.savefig(charts_folder / filename, dpi=115, facecolor="white")
        plt.close(fig)

    fig = plt.figure(figsize=(15, 9), facecolor="#EEF4F7")
    fig.add_artist(plt.Rectangle((0, .845), 1, .155, transform=fig.transFigure, color=NAVY))
    fig.text(.045, .947, "PayPulse", color="white", fontsize=31, weight="bold")
    fig.text(.046, .902, "Digital payment failure & retry analysis", color="#B4DADD", fontsize=13)
    start = transactions["Date"].min().strftime("%d %b")
    end = transactions["Date"].max().strftime("%d %b %Y")
    fig.text(.955, .927, f"{start} – {end}  |  Synthetic data", ha="right", color="white", fontsize=11)

    for index, label in enumerate(["Date · All dates", "Payment method · All", "City · All"]):
        fig.text(.046 + index * .20, .816, label, color=NAVY, fontsize=10,
                 bbox={"facecolor": "white", "edgecolor": LIGHT, "pad": 6})
    values = [f"{kpis['Total Transactions']:,}", f"{kpis['Successful Transactions']:,}",
              f"{kpis['Failed Transactions']:,}", f"{kpis['Payment Failure Rate']:.2%}",
              f"₹{kpis['Initially Failed Payment Amount']:,.2f}"]
    labels = ["Total transactions", "Successful transactions", "Failed transactions",
              "Failure rate", "Failed payment value"]
    for index, (label, value) in enumerate(zip(labels, values)):
        left = .045 + index * .184
        fig.add_artist(plt.Rectangle((left, .688), .172, .093,
                                     transform=fig.transFigure, color="white"))
        fig.text(left + .011, .747, label, color=NAVY, fontsize=10)
        fig.text(left + .011, .71, value, color=TEAL, fontsize=17, weight="bold")

    positions = [(.045, .375, .283, .285), (.351, .375, .283, .285), (.657, .375, .296, .285),
                 (.045, .064, .589, .283), (.657, .064, .296, .283)]
    margins = [.035, .075, .101, .045, .075]
    for (chart, title, _), (left, bottom, width, height), margin in zip(charts, positions, margins):
        fig.add_artist(plt.Rectangle((left, bottom), width, height,
                                     transform=fig.transFigure, color="white", zorder=-1))
        fig.text(left + .014, bottom + height - .034, title, color=NAVY, fontsize=11, weight="bold")
        ax = fig.add_axes([left + margin, bottom + .057, width - margin - .019, height - .113])
        draw_chart(ax, chart, kpis, methods, reasons, hourly, retries)

    fig.text(.045, .027, "Static Power BI layout preview  •  Initial failures include transactions later recovered.",
             color=NAVY, fontsize=9)
    fig.savefig(project_folder / "powerbi" / "Dashboard_Preview.png", dpi=115)
    plt.close(fig)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    raw = pd.read_csv(root / "data" / "payment_transactions.csv")
    print("Missing values before cleaning:")
    print(raw.isna().sum().to_string())
    print(f"Duplicate rows: {raw.duplicated().sum()}")
    transactions = clean_data(raw)
    transactions.to_csv(root / "data" / "cleaned_transactions.csv", index=False, float_format="%.2f")
    kpis, methods, reasons, hourly, retries = summarize(transactions)
    export_charts(root, transactions, kpis, methods, reasons, hourly, retries)
    export_excel(root, transactions, kpis, methods, reasons, hourly, retries)
    printable = pd.Series(kpis, dtype=object)
    for label in ["Payment Success Rate", "Payment Failure Rate", "Retry Recovery Rate"]:
        printable[label] = f"{kpis[label]:.2%}"
    for label in ["Total Attempted Payment Amount", "Initially Failed Payment Amount",
                  "Average Transaction Amount"]:
        printable[label] = f"INR {kpis[label]:,.2f}"
    print(printable.to_string())
