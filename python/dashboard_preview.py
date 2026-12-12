"""Draw the static Power BI preview using the calculated PayPulse summaries."""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import PercentFormatter


NAVY = "#0D2038"
INK = "#142D48"
MUTED = "#4D637A"
TEAL = "#00857F"
MINT = "#82E2D1"
AMBER = "#B85C1A"
GRID = "#E0E9F0"
PAPER = "#F1F6FA"
WHITE = "#FFFFFF"
PAGE_WIDTH = 1600
PAGE_HEIGHT = 1000


def export_dashboard_preview(path, transactions, kpis, methods, reasons, hourly, retries):
    # The layout uses a 1600 × 1000 grid with measurements from the top left.
    fig = plt.figure(figsize=(16, 10), facecolor=PAPER)

    def box(x, y, width, height, fill, border="none", radius=12, zorder=-1):
        fig.add_artist(FancyBboxPatch(
            (x / PAGE_WIDTH, (PAGE_HEIGHT - y - height) / PAGE_HEIGHT),
            width / PAGE_WIDTH, height / PAGE_HEIGHT,
            boxstyle=f"round,pad=0,rounding_size={radius / PAGE_WIDTH}",
            transform=fig.transFigure, facecolor=fill, edgecolor=border,
            linewidth=.8, zorder=zorder,
        ))

    def text(x, y, label, size, color=INK, weight="normal", align="left"):
        fig.text(x / PAGE_WIDTH, 1 - y / PAGE_HEIGHT, label, fontsize=size,
                 color=color, weight=weight, ha=align, va="center", zorder=5)

    def panel(x, y, width, height, heading, detail):
        box(x, y, width, height, WHITE, GRID, radius=15)
        text(x + 24, y + 32, heading, 14, weight="bold")
        text(x + 24, y + 57, detail, 9.5, MUTED)

    def plot(x, y, width, height):
        ax = fig.add_axes([x / PAGE_WIDTH, 1 - (y + height) / PAGE_HEIGHT,
                           width / PAGE_WIDTH, height / PAGE_HEIGHT])
        ax.set_facecolor("none")
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_axisbelow(True)
        ax.tick_params(axis="both", length=0, labelsize=9, colors=MUTED, pad=6)
        return ax

    box(0, 0, PAGE_WIDTH, 225, NAVY, radius=0, zorder=-3)
    box(0, 0, PAGE_WIDTH, 5, MINT, radius=0, zorder=-2)
    text(48, 39, "PAYPULSE", 12, MINT, "bold")
    text(48, 90, "Digital Payment Failure Analysis", 33, WHITE, "bold")
    text(48, 130, "First attempts, failure patterns and payment recovery", 12, "#C6D8EB")
    start = transactions["Date"].min().strftime("%d %b")
    end = transactions["Date"].max().strftime("%d %b %Y")
    text(1552, 68, f"{start} – {end}", 12, WHITE, "bold", "right")
    text(1552, 99, "Synthetic Indian payment data", 10, "#C6D8EB", align="right")

    metrics = [
        ("Total transactions", f"{kpis['Total Transactions']:,}", "All initial attempts", INK),
        ("Successful transactions", f"{kpis['Successful Transactions']:,}",
         f"{kpis['Payment Success Rate']:.2%} of attempts", TEAL),
        ("Failed transactions", f"{kpis['Failed Transactions']:,}", "Initial failures", AMBER),
        ("Failure rate", f"{kpis['Payment Failure Rate']:.2%}", "Failed ÷ total attempts", INK),
        ("Failed payment value", f"₹{kpis['Initially Failed Payment Amount']:,.2f}",
         "Value at initial failure", INK),
    ]
    for index, (label, value, detail, value_color) in enumerate(metrics):
        x = 48 + index * 304
        box(x, 158, 288, 118, WHITE, GRID)
        box(x + 20, 177, 20, 4, value_color, radius=2)
        text(x + 48, 179, label, 10.5, MUTED, "bold")
        text(x + 20, 218, value, 21 if index == 4 else 28, value_color, "bold")
        text(x + 20, 252, detail, 9, MUTED)

    for x, width, label in [(48, 144, "Date  ·  All"), (204, 204, "Payment method  ·  All"),
                            (420, 128, "City  ·  All")]:
        box(x, 294, width, 34, WHITE, GRID, radius=7)
        text(x + 13, 311, label, 9.5, MUTED)

    panel(48, 348, 352, 293, "Payment outcomes", "Status at the first attempt")
    ax = plot(78, 415, 292, 145)
    ax.pie(
        [kpis["Successful Transactions"], kpis["Failed Transactions"]],
        startangle=90, counterclock=False, radius=1.08, colors=[TEAL, "#DC8A43"],
        wedgeprops={"width": .21, "edgecolor": WHITE, "linewidth": 1.5},
    )
    ax.text(0, .10, f"{kpis['Payment Success Rate']:.2%}", ha="center",
            va="center", fontsize=16, color=INK, weight="bold")
    ax.text(0, -.26, "success rate", ha="center", va="center", fontsize=9, color=MUTED)
    for row, (label, value, fill) in enumerate([
        ("Successful", kpis["Successful Transactions"], TEAL),
        ("Failed", kpis["Failed Transactions"], "#DC8A43"),
    ]):
        y = 583 + row * 28
        box(74, y - 5, 11, 11, fill, radius=3, zorder=2)
        text(96, y, label, 10, MUTED)
        text(374, y, f"{value:,}", 11, INK, "bold", "right")

    panel(420, 348, 552, 293, "Failure rate by method", "Initial failures ÷ attempts for each method")
    ax = plot(483, 431, 459, 163)
    method_labels = [label.replace(" ", "\n") for label in methods.index]
    rates = methods["Failure Rate"]
    bars = ax.bar(method_labels, rates, width=.55, zorder=3,
                  color=[TEAL] + ["#9BB5CB"] * (len(method_labels) - 1))
    ax.bar_label(bars, labels=[f"{rate:.2%}" for rate in rates],
                 padding=4, fontsize=9.5, color=INK, weight="bold")
    ax.set_ylim(0, max(.14, rates.max() * 1.25))
    ax.set_yticks([0, .04, .08, .12])
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.grid(axis="y", color=GRID, linewidth=.8)

    panel(992, 348, 560, 293, "Top failure reasons", "Count of failed initial attempts")
    ax = plot(1198, 423, 310, 189)
    bars = ax.barh(reasons.index, reasons, height=.53, zorder=3,
                   color=[TEAL] + ["#9BB5CB"] * (len(reasons) - 1))
    ax.invert_yaxis()
    ax.set_xlim(0, max(1, reasons.max()) * 1.24)
    ax.set_xticks([])
    ax.tick_params(axis="y", labelsize=9)
    ax.bar_label(bars, fmt="%d", padding=6, fontsize=9.5, color=INK, weight="bold")

    busiest_hour = int(hourly.idxmax())
    busiest_count = int(hourly.max())
    panel(48, 661, 924, 279, "Initial failures by hour", "Count of failed initial attempts  ·  IST")
    text(945, 694, f"Peak  {busiest_hour:02d}:00  ·  {busiest_count:,} failures",
         10, TEAL, "bold", "right")
    ax = plot(111, 749, 827, 153)
    ax.fill_between(hourly.index, hourly, color="#D7F2ED", zorder=2)
    ax.plot(hourly.index, hourly, color=TEAL, linewidth=2.5, zorder=3)
    ax.scatter([busiest_hour], [busiest_count], s=52, color=TEAL,
               edgecolors=WHITE, linewidth=1.2, zorder=4)
    ax.set_xlim(0, 23)
    ax.set_ylim(0, max(1, busiest_count) * 1.14)
    ax.set_xticks([0, 4, 8, 12, 16, 20, 23], ["00:00", "04:00", "08:00", "12:00", "16:00", "20:00", "23:00"])
    ax.grid(axis="y", color=GRID, linewidth=.8)

    panel(992, 661, 560, 279, "Retry recovery", "Failed payments that received a retry")
    text(1016, 757, f"{kpis['Retry Recovery Rate']:.2%}", 24, TEAL, "bold")
    text(1180, 757, "recovered after retry", 10, MUTED)
    ax = plot(1173, 803, 329, 103)
    bars = ax.barh(retries.index, retries, height=.46, color=[TEAL, "#DC8A43"])
    ax.invert_yaxis()
    ax.set_xlim(0, max(1, retries.max()) * 1.24)
    ax.set_xticks([])
    ax.bar_label(bars, fmt="%d", padding=6, fontsize=10, color=INK, weight="bold")

    text(48, 967, "Static Power BI preview", 9, MUTED, "bold")
    text(1552, 967, "Initial failures include payments later recovered.",
         9, MUTED, align="right")

    fig.savefig(path, dpi=125, facecolor=PAPER)
    plt.close(fig)
