"""Export a formatted Excel report with live formulas and cached Python values."""

import xlsxwriter

NAVY = "#122744"
TEAL = "#087E82"
INR = '"₹"#,##0.00'


def export_excel(project_folder, transactions, kpis, methods, reasons, hourly, retries):
    output = project_folder / "excel" / "PayPulse_Analysis.xlsx"
    output.parent.mkdir(exist_ok=True)
    with xlsxwriter.Workbook(output) as book:
        data = book.add_worksheet("Transaction Data")
        kpi = book.add_worksheet("KPI Summary")
        analysis = book.add_worksheet("Payment Analysis")
        dashboard = book.add_worksheet("Dashboard")
        dashboard.activate()

        title = book.add_format({"bold": True, "font_size": 20, "font_color": "white",
                                 "bg_color": NAVY, "valign": "vcenter"})
        header = book.add_format({"bold": True, "font_color": "white", "bg_color": TEAL})
        note = book.add_format({"font_color": NAVY, "bg_color": "#EAF4F6", "valign": "vcenter"})
        money = book.add_format({"num_format": INR})
        count = book.add_format({"num_format": "#,##0"})
        percent = book.add_format({"num_format": "0.00%"})
        date = book.add_format({"num_format": "yyyy-mm-dd"})
        failed_style = book.add_format({"bg_color": "#FDE8E7", "font_color": "#9B2B2B"})
        recovered_style = book.add_format({"bg_color": "#DDF3EB", "font_color": "#12674C"})

        for sheet in [data, kpi, analysis, dashboard]:
            sheet.hide_gridlines(2)
            sheet.set_tab_color(TEAL)
        data.set_column("A:A", 17)
        data.set_column("B:B", 14)
        data.set_column("C:C", 9)
        data.set_column("D:D", 16)
        data.set_column("E:E", 23)
        data.set_column("F:F", 17)
        data.set_column("G:J", 23)
        data.freeze_panes(1, 0)
        data.add_table(0, 0, len(transactions), 9, {
            "name": "Payments", "style": "Table Style Medium 2",
            "columns": [{"header": name} for name in transactions.columns],
        })
        for row, transaction in enumerate(transactions.itertuples(index=False, name=None), start=1):
            data.write_row(row, 0, transaction)
            data.write_datetime(row, 1, transaction[1].to_pydatetime(), date)
            data.write_number(row, 5, transaction[5], money)
        for column, label, style in [("G", "Failed", failed_style), ("J", "Recovered", recovered_style)]:
            data.conditional_format(f"{column}2:{column}{len(transactions) + 1}", {
                "type": "cell", "criteria": "==", "value": f'"{label}"', "format": style,
            })

        kpi.set_column("A:A", 36)
        kpi.set_column("B:B", 20)
        kpi.set_column("C:C", 69)
        kpi.set_row(0, 36)
        kpi.merge_range("A1:C1", "  Payment KPIs", title)
        kpi.merge_range("A2:C2", "  Synthetic data • One row per initial payment attempt", note)
        kpi.write_row("A4", ["Metric", "Value", "Definition"], header)
        formulas = [
            ("Total Transactions", '=COUNT(Payments[Hour])', count, "Number of original payment attempts."),
            ("Successful Transactions", '=COUNTIF(Payments[Status],"Successful")', count, "Successful on the first attempt."),
            ("Failed Transactions", '=COUNTIF(Payments[Status],"Failed")', count, "Failed on the first attempt."),
            ("Payment Success Rate", '=IFERROR(B6/B5,0)', percent, "First-attempt successes divided by original attempts."),
            ("Payment Failure Rate", '=IFERROR(B7/B5,0)', percent, "First-attempt failures divided by original attempts."),
            ("Total Attempted Payment Amount", '=SUM(Payments[Amount])', money, "Value of all original attempts."),
            ("Initially Failed Payment Amount", '=SUMIF(Payments[Status],"Failed",Payments[Amount])', money,
             "Initial failed value, including payments recovered after a retry."),
            ("Recovered Transactions", '=COUNTIF(Payments[Retry_Status],"Recovered")', count, "First attempt failed and the retry succeeded."),
            ("Retry Recovery Rate", '=IFERROR(B12/B14,0)', percent, "Recovered divided by actually retried."),
            ("Retried Transactions", '=SUM(B12,COUNTIF(Payments[Retry_Status],"Retry failed"))', count,
             "Initial failures for which a retry was attempted."),
            ("Average Transaction Amount", '=IFERROR(AVERAGE(Payments[Amount]),0)', money, "Mean amount per original transaction."),
        ]
        for row, (label, formula, fmt, definition) in enumerate(formulas, start=4):
            kpi.write(row, 0, label)
            kpi.write_formula(row, 1, formula, fmt, float(kpis[label]))
            kpi.write(row, 2, definition)

        analysis.set_column("A:A", 24)
        analysis.set_column("B:D", 14)
        analysis.set_column("F:F", 25)
        analysis.set_column("G:G", 14)
        analysis.set_column("I:J", 15)
        analysis.set_column("L:L", 19)
        analysis.set_column("M:M", 14)
        analysis.set_row(0, 36)
        analysis.merge_range("A1:M1", "  Payment breakdowns", title)
        analysis.merge_range("A2:M2", "  Formula-driven summaries for the dashboard charts", note)
        for cell, labels in [
            ("A4", ["Payment method", "Attempts", "Failures", "Failure rate"]),
            ("F4", ["Failure reason", "Failures"]),
            ("I4", ["Hour (IST)", "Failures"]),
            ("L4", ["Retry outcome", "Count"]),
        ]:
            analysis.write_row(cell, labels, header)

        for row, (method, values) in enumerate(methods.iterrows(), start=5):
            analysis.write(f"A{row}", method)
            analysis.write_formula(f"B{row}", f'=COUNTIF(Payments[Payment_Method],A{row})',
                                   count, int(values["Attempts"]))
            analysis.write_formula(f"C{row}", f'=COUNTIFS(Payments[Payment_Method],A{row},Payments[Status],"Failed")',
                                   count, int(values["Failures"]))
            analysis.write_formula(f"D{row}", f'=IF(B{row}=0,0,C{row}/B{row})',
                                   percent, float(values["Failure Rate"]))
        analysis.conditional_format("D5:D9", {"type": "data_bar", "bar_color": "#47B6B2"})
        for row, (reason, failures) in enumerate(reasons.items(), start=5):
            analysis.write(f"F{row}", reason)
            analysis.write_formula(f"G{row}", f'=COUNTIFS(Payments[Failure_Reason],F{row},Payments[Status],"Failed")',
                                   count, int(failures))
        for row, (hour, failures) in enumerate(hourly.items(), start=5):
            analysis.write(f"I{row}", hour)
            analysis.write_formula(f"J{row}", f'=COUNTIFS(Payments[Hour],I{row},Payments[Status],"Failed")',
                                   count, int(failures))
        for row, (outcome, number) in enumerate(retries.items(), start=5):
            analysis.write(f"L{row}", outcome)
            analysis.write_formula(f"M{row}", f'=COUNTIF(Payments[Retry_Status],L{row})', count, int(number))

        dashboard.set_column("A:O", 13)
        dashboard.set_row(0, 40)
        dashboard.set_row(2, 23)
        dashboard.set_row(3, 30)
        dashboard.merge_range("A1:O1", "  PayPulse | Digital Payment Failure Analysis", title)
        dashboard.merge_range("A2:O2", "  January–March 2025 • Synthetic transactions • Initial payment outcomes", note)
        for index, (label, source, pattern) in enumerate([
            ("Total transactions", 5, "#,##0"),
            ("Successful transactions", 6, "#,##0"),
            ("Failed transactions", 7, "#,##0"),
            ("Failure rate", 9, "0.00%"),
            ("Failed payment value", 11, INR),
        ]):
            col = index * 3
            card_header = book.add_format({"bold": True, "bg_color": NAVY, "font_color": "white",
                                           "align": "center", "valign": "vcenter"})
            card = book.add_format({"bold": True, "font_size": 17, "font_color": TEAL,
                                    "bg_color": "#EAF4F6", "align": "center", "valign": "vcenter",
                                    "num_format": pattern})
            dashboard.merge_range(2, col, 2, col + 2, label, card_header)
            dashboard.merge_range(3, col, 3, col + 2, "", card)
            dashboard.write_formula(3, col, f"='KPI Summary'!B{source}", card,
                                    float(kpis[formulas[source - 5][0]]))

        charts = [
            ("doughnut", "Initial payment outcomes", "KPI Summary", "A6:A7", "B6:B7", "A7"),
            ("column", "Failure rate by payment method", "Payment Analysis", "A5:A9", "D5:D9", "F7"),
            ("bar", "Most common failure reasons", "Payment Analysis", "F5:F9", "G5:G9", "K7"),
            ("line", "Initial failures by hour (IST)", "Payment Analysis", "I5:I28", "J5:J28", "A21"),
            ("bar", "Outcomes of attempted retries", "Payment Analysis", "L5:L6", "M5:M6", "K21"),
        ]
        for kind, label, sheet, categories, values, anchor in charts:
            chart = book.add_chart({"type": kind})
            series = {"categories": f"='{sheet}'!${categories.replace(':', ':$')}",
                      "values": f"='{sheet}'!${values.replace(':', ':$')}"}
            if kind == "doughnut":
                series["points"] = [{"fill": {"color": TEAL}}, {"fill": {"color": NAVY}}]
                chart.set_legend({"position": "bottom"})
                chart.set_hole_size(66)
            else:
                chart.set_legend({"none": True})
                series["fill"] = {"color": TEAL}
                series["line"] = {"color": TEAL}
            if kind == "column":
                chart.set_y_axis({"num_format": "0%", "min": 0})
            if kind == "bar":
                chart.set_y_axis({"reverse": True})
                chart.set_x_axis({"min": 0})
            chart.add_series(series)
            chart.set_title({"name": label, "name_font": {"color": NAVY, "size": 12}})
            chart.set_chartarea({"border": {"color": "#D9E6EC"}})
            chart.set_size({"width": 860 if kind == "line" else 432, "height": 255})
            dashboard.insert_chart(anchor, chart)
        dashboard.merge_range("A35:O35", "  Retry charts exclude payments with no retry attempt. Failed value includes later recoveries.", note)
