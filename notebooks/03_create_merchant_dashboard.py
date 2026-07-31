"""Create the management-facing merchant onboarding Excel dashboard."""

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "outputs" / "merchant_decision_output.xlsx"
OUTPUT_FILE = PROJECT_ROOT / "outputs" / "merchant_onboarding_dashboard.xlsx"

DECISION_ORDER = ["Approve", "Conditional Approve", "Manual Review", "Reject"]
RISK_ORDER = ["Low", "Medium", "High", "Critical"]


def create_formats(workbook: object) -> dict[str, object]:
    return {
        "title": workbook.add_format(
            {"bold": True, "font_size": 20, "font_color": "#FFFFFF", "bg_color": "#17365D", "align": "left", "valign": "vcenter"}
        ),
        "subtitle": workbook.add_format(
            {"font_size": 10, "font_color": "#5B6573", "italic": True, "text_wrap": True, "valign": "vcenter"}
        ),
        "section": workbook.add_format(
            {"bold": True, "font_size": 11, "font_color": "#FFFFFF", "bg_color": "#2F75B5", "align": "left", "valign": "vcenter"}
        ),
        "header": workbook.add_format(
            {"bold": True, "font_color": "#FFFFFF", "bg_color": "#4472C4", "align": "center", "valign": "vcenter", "text_wrap": True}
        ),
        "mini_header": workbook.add_format(
            {"bold": True, "font_size": 9, "font_color": "#FFFFFF", "bg_color": "#4472C4", "align": "center", "valign": "vcenter"}
        ),
        "mini_label": workbook.add_format(
            {"font_size": 9, "font_color": "#25364A", "bg_color": "#F7F9FC", "bottom": 1, "bottom_color": "#D9E2F3", "valign": "vcenter"}
        ),
        "mini_integer": workbook.add_format(
            {"font_size": 9, "font_color": "#25364A", "bg_color": "#F7F9FC", "bottom": 1, "bottom_color": "#D9E2F3", "align": "right", "valign": "vcenter", "num_format": "#,##0"}
        ),
        "kpi_label": workbook.add_format(
            {"bold": True, "font_size": 9, "font_color": "#FFFFFF", "bg_color": "#5B9BD5", "align": "center", "valign": "vcenter"}
        ),
        "kpi_value": workbook.add_format(
            {"bold": True, "font_size": 17, "font_color": "#17365D", "bg_color": "#EAF2F8", "align": "center", "valign": "vcenter", "border": 1, "border_color": "#B4C6E7", "num_format": "#,##0"}
        ),
        "kpi_score": workbook.add_format(
            {"bold": True, "font_size": 17, "font_color": "#17365D", "bg_color": "#EAF2F8", "align": "center", "valign": "vcenter", "border": 1, "border_color": "#B4C6E7", "num_format": "0.0"}
        ),
        "kpi_pct": workbook.add_format(
            {"bold": True, "font_size": 17, "font_color": "#17365D", "bg_color": "#EAF2F8", "align": "center", "valign": "vcenter", "border": 1, "border_color": "#B4C6E7", "num_format": "0.0%"}
        ),
        "integer": workbook.add_format({"num_format": "#,##0", "valign": "top"}),
        "decimal": workbook.add_format({"num_format": "#,##0.00", "valign": "top"}),
        "score": workbook.add_format({"num_format": "0.0", "valign": "top"}),
        "percentage": workbook.add_format({"num_format": "0.0%", "valign": "top"}),
        "date": workbook.add_format({"num_format": "yyyy-mm-dd", "valign": "top"}),
        "wrap": workbook.add_format({"text_wrap": True, "valign": "top"}),
        "note": workbook.add_format({"font_color": "#5B6573", "italic": True, "text_wrap": True, "valign": "top"}),
        "urgent": workbook.add_format({"bg_color": "#F4CCCC", "font_color": "#9C0006", "bold": True}),
        "high": workbook.add_format({"bg_color": "#FCE4D6", "font_color": "#843C0C", "bold": True}),
    }


def build_summaries(decisions: pd.DataFrame, reason_summary: pd.DataFrame) -> dict[str, pd.DataFrame]:
    total = len(decisions)
    decision_distribution = (
        decisions["decision_status"]
        .value_counts()
        .reindex(DECISION_ORDER, fill_value=0)
        .rename_axis("Decision Status")
        .reset_index(name="Applications")
    )
    decision_distribution["Rate"] = decision_distribution["Applications"] / total

    risk_distribution = (
        decisions["risk_band"]
        .value_counts()
        .reindex(RISK_ORDER, fill_value=0)
        .rename_axis("Risk Band")
        .reset_index(name="Applications")
    )
    risk_distribution["Rate"] = risk_distribution["Applications"] / total

    top_reasons = reason_summary.head(8).copy()

    elevated = decisions[
        (decisions["mcc_category"] != "Standard")
        | (decisions["high_risk_product_flag"] == "Yes")
    ].copy()
    high_risk_categories = (
        elevated.groupby(["business_category", "mcc_code", "mcc_category"], dropna=False)
        .agg(
            applications=("application_id", "size"),
            manual_or_reject=("decision_status", lambda values: values.isin(["Manual Review", "Reject"]).sum()),
            average_risk_score=("merchant_risk_score", "mean"),
        )
        .reset_index()
        .sort_values(["manual_or_reject", "applications", "average_risk_score"], ascending=False)
        .head(7)
    )
    high_risk_categories["average_risk_score"] = high_risk_categories["average_risk_score"].round(1)

    documentation_fields = [
        ("Business licence missing", "business_license_provided"),
        ("UBO not identified", "ubo_identified"),
        ("Director ID not verified", "director_id_verified"),
        ("Bank account not verified", "bank_account_verified"),
        ("Source of funds not verified", "source_of_funds_verified"),
        ("Business purpose unclear", "business_purpose_clear"),
    ]
    documentation_gaps = pd.DataFrame(
        {
            "Documentation Gap": [label for label, _ in documentation_fields],
            "Applications": [int((decisions[field] == "No").sum()) for _, field in documentation_fields],
        }
    ).sort_values("Applications", ascending=False)

    screening_fields = [
        ("Sanctions hit", "sanctions_hit"),
        ("PEP flag", "pep_flag"),
        ("Adverse media", "adverse_media_flag"),
        ("Prior processor terminated", "previous_processor_terminated"),
        ("Restricted business", "restricted_business_flag"),
        ("Prohibited business", "prohibited_business_flag"),
        ("High-risk country", "high_risk_country_exposure"),
    ]
    screening_flags = pd.DataFrame(
        {
            "Screening / Policy Flag": [label for label, _ in screening_fields],
            "Applications": [int((decisions[field] == "Yes").sum()) for _, field in screening_fields],
        }
    ).sort_values("Applications", ascending=False)

    manual_queue = (
        decisions.loc[decisions["decision_status"] == "Manual Review", "review_queue"]
        .value_counts()
        .reindex(["KYB Review", "Financial Crime Review", "Payment Risk Review"], fill_value=0)
        .rename_axis("Review Queue")
        .reset_index(name="Applications")
    )

    priority_rank = {"Urgent": 0, "High": 1, "Normal": 2, "Low": 3}
    priority_cases = decisions[
        decisions["sla_priority"].isin(["Urgent", "High"])
        & decisions["decision_status"].isin(["Manual Review", "Reject"])
    ].copy()
    priority_cases["_priority_rank"] = priority_cases["sla_priority"].map(priority_rank)
    priority_cases = priority_cases.sort_values(
        ["_priority_rank", "merchant_risk_score"], ascending=[True, False]
    ).head(10)
    priority_cases = priority_cases[
        [
            "application_id",
            "merchant_name",
            "business_category",
            "decision_status",
            "merchant_risk_score",
            "primary_reason_code",
            "review_queue",
            "sla_priority",
        ]
    ]

    return {
        "decision_distribution": decision_distribution,
        "risk_distribution": risk_distribution,
        "top_reasons": top_reasons,
        "high_risk_categories": high_risk_categories,
        "documentation_gaps": documentation_gaps,
        "screening_flags": screening_flags,
        "manual_queue": manual_queue,
        "priority_cases": priority_cases,
    }


def write_dashboard(
    writer: pd.ExcelWriter,
    decisions: pd.DataFrame,
    summaries: dict[str, pd.DataFrame],
    formats: dict[str, object],
) -> None:
    workbook = writer.book
    dashboard = workbook.add_worksheet("Dashboard")
    writer.sheets["Dashboard"] = dashboard
    data_tables = workbook.add_worksheet("Data Tables")
    writer.sheets["Data Tables"] = data_tables

    dashboard.activate()
    dashboard.hide_gridlines(2)
    dashboard.set_zoom(75)
    dashboard.set_tab_color("#17365D")
    dashboard.freeze_panes(10, 0)
    dashboard.set_landscape()
    dashboard.fit_to_pages(1, 2)
    dashboard.set_margins(0.25, 0.25, 0.35, 0.35)
    dashboard.print_area("A1:P67")

    column_widths = {
        "A": 15, "B": 19, "C": 18, "D": 16, "E": 13, "F": 20, "G": 20, "H": 12,
        "I": 24, "J": 12, "K": 3, "L": 24, "M": 12, "N": 24, "O": 12, "P": 12,
    }
    for column, width in column_widths.items():
        dashboard.set_column(f"{column}:{column}", width)
    dashboard.set_row(0, 31)
    dashboard.set_row(1, 17)
    dashboard.set_row(2, 17)
    dashboard.set_row(3, 6)
    dashboard.set_row(4, 21)
    dashboard.set_row(5, 30)
    dashboard.set_row(6, 6)
    dashboard.set_row(7, 21)
    dashboard.set_row(8, 30)
    dashboard.set_row(9, 6)
    for row in range(10, 26):
        dashboard.set_row(row, 17)
    dashboard.set_row(26, 8)
    for row in range(27, 42):
        dashboard.set_row(row, 17)
    dashboard.set_row(42, 8)
    dashboard.merge_range("A1:P1", "Merchant Onboarding & KYC/KYB Risk Decision Workflow", formats["title"])
    dashboard.merge_range(
        "A2:P3",
        "Management dashboard | 500 synthetic applications | Rule-based decisions with explainable reason codes",
        formats["subtitle"],
    )

    total = len(decisions)
    approved = int((decisions["decision_status"] == "Approve").sum())
    conditional = int((decisions["decision_status"] == "Conditional Approve").sum())
    manual = int((decisions["decision_status"] == "Manual Review").sum())
    rejected = int((decisions["decision_status"] == "Reject").sum())
    high_priority = int(
        (
            decisions["sla_priority"].isin(["High", "Urgent"])
            & (decisions["decision_status"] != "Approve")
        ).sum()
    )
    kpis = [
        ("Total Applications", total, "integer"),
        ("Approved", approved, "integer"),
        ("Conditional Approved", conditional, "integer"),
        ("Manual Review", manual, "integer"),
        ("Rejected", rejected, "integer"),
        ("Approval Rate", (approved + conditional) / total, "percentage"),
        ("Manual Review Rate", manual / total, "percentage"),
        ("Reject Rate", rejected / total, "percentage"),
        ("Average Risk Score", float(decisions["merchant_risk_score"].mean()), "score"),
        ("High Priority Cases", high_priority, "integer"),
    ]
    card_columns = [("A", "C"), ("D", "F"), ("G", "I"), ("J", "L"), ("M", "O")]
    for index, (label, value, kind) in enumerate(kpis):
        row_start = 5 if index < 5 else 8
        first_col, last_col = card_columns[index % 5]
        dashboard.merge_range(f"{first_col}{row_start}:{last_col}{row_start}", label, formats["kpi_label"])
        value_format = formats["kpi_pct"] if kind == "percentage" else formats["kpi_score"] if kind == "score" else formats["kpi_value"]
        dashboard.merge_range(f"{first_col}{row_start + 1}:{last_col}{row_start + 1}", value, value_format)

    # Keep chart inputs together on a dedicated hidden worksheet. The chart
    # objects explicitly opt in to plotting hidden data for reliable Excel display.
    decision_distribution = summaries["decision_distribution"]
    risk_distribution = summaries["risk_distribution"]
    top_reasons = summaries["top_reasons"]
    doc_gaps = summaries["documentation_gaps"]
    screening = summaries["screening_flags"]

    data_tables.hide_gridlines(2)
    data_tables.set_column("A:A", 24)
    data_tables.set_column("B:B", 14, formats["integer"])
    data_tables.set_column("D:D", 18)
    data_tables.set_column("E:E", 14, formats["integer"])
    data_tables.set_column("G:G", 28)
    data_tables.set_column("H:H", 14, formats["integer"])
    data_tables.set_column("J:J", 30)
    data_tables.set_column("K:K", 14, formats["integer"])
    data_tables.set_column("M:M", 30)
    data_tables.set_column("N:N", 14, formats["integer"])

    data_tables.merge_range("A1:B1", "decision_status_summary", formats["section"])
    data_tables.write_row("A2", ["Decision Status", "Applications"], formats["header"])
    for row, values in enumerate(
        decision_distribution[["Decision Status", "Applications"]].itertuples(index=False, name=None),
        start=2,
    ):
        data_tables.write(row, 0, values[0])
        data_tables.write_number(row, 1, int(values[1]), formats["integer"])

    data_tables.merge_range("D1:E1", "risk_band_summary", formats["section"])
    data_tables.write_row("D2", ["Risk Band", "Applications"], formats["header"])
    for row, values in enumerate(
        risk_distribution[["Risk Band", "Applications"]].itertuples(index=False, name=None),
        start=2,
    ):
        data_tables.write(row, 3, values[0])
        data_tables.write_number(row, 4, int(values[1]), formats["integer"])

    data_tables.merge_range("G1:H1", "reason_code_summary", formats["section"])
    data_tables.write_row("G2", ["Reason Code", "Cases"], formats["header"])
    for row, values in enumerate(
        top_reasons[["reason_code", "case_count"]].itertuples(index=False, name=None),
        start=2,
    ):
        data_tables.write(row, 6, values[0])
        data_tables.write_number(row, 7, int(values[1]), formats["integer"])

    data_tables.merge_range("J1:K1", "documentation_gap_summary", formats["section"])
    data_tables.write_row("J2", ["Documentation Gap", "Applications"], formats["header"])
    for row, values in enumerate(doc_gaps.itertuples(index=False, name=None), start=2):
        data_tables.write(row, 9, values[0])
        data_tables.write_number(row, 10, int(values[1]), formats["integer"])

    data_tables.merge_range("M1:N1", "screening_red_flag_summary", formats["section"])
    data_tables.write_row("M2", ["Screening / Policy Flag", "Applications"], formats["header"])
    for row, values in enumerate(screening.itertuples(index=False, name=None), start=2):
        data_tables.write(row, 12, values[0])
        data_tables.write_number(row, 13, int(values[1]), formats["integer"])

    def write_visible_summary(
        start_row: int,
        title: str,
        label_header: str,
        rows: list[tuple[object, object]],
    ) -> None:
        dashboard.merge_range(start_row, 13, start_row, 15, title, formats["section"])
        dashboard.write(start_row + 1, 13, label_header, formats["mini_header"])
        dashboard.merge_range(start_row + 1, 14, start_row + 1, 15, "Applications", formats["mini_header"])
        for offset, (label, value) in enumerate(rows, start=2):
            dashboard.write(start_row + offset, 13, label, formats["mini_label"])
            dashboard.merge_range(
                start_row + offset,
                14,
                start_row + offset,
                15,
                int(value),
                formats["mini_integer"],
            )

    write_visible_summary(
        10,
        "Decision Summary",
        "Decision Status",
        list(decision_distribution[["Decision Status", "Applications"]].itertuples(index=False, name=None)),
    )
    write_visible_summary(
        17,
        "Risk Summary",
        "Risk Band",
        list(risk_distribution[["Risk Band", "Applications"]].itertuples(index=False, name=None)),
    )
    write_visible_summary(
        27,
        "Top Reason Summary",
        "Reason Code",
        list(top_reasons[["reason_code", "case_count"]].itertuples(index=False, name=None)),
    )

    decision_chart = workbook.add_chart({"type": "column"})
    decision_chart.add_series(
        {
            "name": "Applications",
            "categories": "='Data Tables'!$A$3:$A$6",
            "values": "='Data Tables'!$B$3:$B$6",
            "points": [
                {"fill": {"color": "#70AD47"}},
                {"fill": {"color": "#FFC000"}},
                {"fill": {"color": "#ED7D31"}},
                {"fill": {"color": "#C00000"}},
            ],
            "data_labels": {"value": True, "position": "outside_end"},
        }
    )
    decision_chart.show_hidden_data()
    decision_chart.set_title(
        {"name": "Decision Status Distribution", "name_font": {"size": 12, "bold": True, "color": "#17365D"}}
    )
    decision_chart.set_legend({"none": True})
    decision_chart.set_x_axis({"label_position": "low", "num_font": {"size": 9}})
    decision_chart.set_y_axis(
        {"name": "Applications", "major_gridlines": {"visible": False}, "num_format": "#,##0", "min": 0}
    )
    decision_chart.set_chartarea({"fill": {"color": "#FFFFFF"}, "border": {"color": "#D9E2F3"}})
    decision_chart.set_plotarea({"fill": {"color": "#FFFFFF"}, "border": {"none": True}})
    decision_chart.set_size({"width": 560, "height": 330})
    dashboard.insert_chart("B11", decision_chart, {"x_offset": 4, "y_offset": 4})

    risk_chart = workbook.add_chart({"type": "column"})
    risk_chart.add_series(
        {
            "name": "Applications",
            "categories": "='Data Tables'!$D$3:$D$6",
            "values": "='Data Tables'!$E$3:$E$6",
            "points": [
                {"fill": {"color": "#70AD47"}},
                {"fill": {"color": "#FFC000"}},
                {"fill": {"color": "#ED7D31"}},
                {"fill": {"color": "#C00000"}},
            ],
            "data_labels": {"value": True},
        }
    )
    risk_chart.show_hidden_data()
    risk_chart.set_title(
        {"name": "Risk Band Distribution", "name_font": {"size": 12, "bold": True, "color": "#17365D"}}
    )
    risk_chart.set_legend({"none": True})
    risk_chart.set_x_axis({"label_position": "low", "num_font": {"size": 9}})
    risk_chart.set_y_axis(
        {"name": "Applications", "major_gridlines": {"visible": False}, "num_format": "#,##0", "min": 0}
    )
    risk_chart.set_chartarea({"fill": {"color": "#FFFFFF"}, "border": {"color": "#D9E2F3"}})
    risk_chart.set_plotarea({"fill": {"color": "#FFFFFF"}, "border": {"none": True}})
    risk_chart.set_size({"width": 520, "height": 330})
    dashboard.insert_chart("H11", risk_chart, {"x_offset": 4, "y_offset": 4})

    reason_chart = workbook.add_chart({"type": "bar"})
    reason_end_row = 2 + len(top_reasons)
    reason_chart.add_series(
        {
            "name": "Cases",
            "categories": f"='Data Tables'!$G$3:$G${reason_end_row}",
            "values": f"='Data Tables'!$H$3:$H${reason_end_row}",
            "fill": {"color": "#5B9BD5"},
            "data_labels": {"value": True, "position": "outside_end"},
        }
    )
    reason_chart.show_hidden_data()
    reason_chart.set_title(
        {"name": "Top Reason Codes", "name_font": {"size": 12, "bold": True, "color": "#17365D"}}
    )
    reason_chart.set_legend({"none": True})
    reason_chart.set_x_axis(
        {"name": "Applications", "major_gridlines": {"visible": False}, "num_format": "#,##0", "min": 0}
    )
    reason_chart.set_y_axis({"reverse": True, "num_font": {"size": 9}})
    reason_chart.set_chartarea({"fill": {"color": "#FFFFFF"}, "border": {"color": "#D9E2F3"}})
    reason_chart.set_plotarea({"fill": {"color": "#FFFFFF"}, "border": {"none": True}})
    reason_chart.set_size({"width": 1120, "height": 310})
    dashboard.insert_chart("B28", reason_chart, {"x_offset": 4, "y_offset": 4})

    data_tables.hide()

    # Compact operational tables.
    dashboard.merge_range("A44:F44", "High-Risk MCC / Business Category", formats["section"])
    high_risk = summaries["high_risk_categories"].rename(
        columns={
            "business_category": "Business Category",
            "mcc_code": "MCC",
            "mcc_category": "MCC Risk",
            "applications": "Applications",
            "manual_or_reject": "Manual / Reject",
            "average_risk_score": "Avg Score",
        }
    )
    dashboard.write_row("A45", high_risk.columns.tolist(), formats["header"])
    for row, values in enumerate(high_risk.itertuples(index=False, name=None), start=45):
        for column, value in enumerate(values):
            cell_format = formats["score"] if column == 5 else formats["integer"] if column in {3, 4} else None
            dashboard.write(row, column, value, cell_format)

    dashboard.merge_range("I44:J44", "Documentation Gaps", formats["section"])
    dashboard.write_row("I45", doc_gaps.columns.tolist(), formats["header"])
    for row, values in enumerate(doc_gaps.itertuples(index=False, name=None), start=45):
        dashboard.write(row, 8, values[0], formats["wrap"])
        dashboard.write_number(row, 9, int(values[1]), formats["integer"])

    dashboard.merge_range("L44:M44", "Screening Red Flags", formats["section"])
    dashboard.write_row("L45", screening.columns.tolist(), formats["header"])
    for row, values in enumerate(screening.itertuples(index=False, name=None), start=45):
        dashboard.write(row, 11, values[0], formats["wrap"])
        dashboard.write_number(row, 12, int(values[1]), formats["integer"])

    dashboard.merge_range("A55:P55", "Top Priority Review Cases", formats["section"])
    priority_cases = summaries["priority_cases"].rename(
        columns={
            "application_id": "Application ID",
            "merchant_name": "Merchant Name",
            "business_category": "Business Category",
            "decision_status": "Decision",
            "merchant_risk_score": "Risk Score",
            "primary_reason_code": "Primary Reason",
            "review_queue": "Review Queue",
            "sla_priority": "Priority",
        }
    )
    dashboard.write_row("A56", priority_cases.columns.tolist(), formats["header"])
    for row, values in enumerate(priority_cases.itertuples(index=False, name=None), start=56):
        for column, value in enumerate(values):
            cell_format = formats["score"] if column == 4 else formats["wrap"] if column in {1, 2, 5, 6} else None
            dashboard.write(row, column, value, cell_format)
    dashboard.set_row(55, 30)
    for row in range(56, 66):
        dashboard.set_row(row, 24)
    if len(priority_cases) > 0:
        dashboard.conditional_format(56, 7, 55 + len(priority_cases), 7, {"type": "text", "criteria": "containing", "value": "Urgent", "format": formats["urgent"]})
        dashboard.conditional_format(56, 7, 55 + len(priority_cases), 7, {"type": "text", "criteria": "containing", "value": "High", "format": formats["high"]})

    dashboard.merge_range(
        "J56:P58",
        "Scope note: synthetic data only; simplified rule-based workflow; no real merchant data or live sanctions/PEP/adverse-media integration; not a production risk engine.",
        formats["note"],
    )


def recommended_width(column: str, values: pd.Series) -> int:
    fixed = {
        "application_id": 13,
        "merchant_id": 12,
        "merchant_name": 21,
        "application_date": 13,
        "mcc_code": 10,
        "expected_monthly_tpv": 18,
        "average_ticket_size": 16,
        "expected_monthly_transaction_count": 18,
        "refund_rate_proxy": 15,
        "chargeback_rate_proxy": 17,
        "ubo_ownership_percentage": 17,
        "merchant_risk_score": 15,
        "all_reason_codes": 42,
        "recommended_action": 48,
        "description": 75,
        "rule": 55,
    }
    if column in fixed:
        return fixed[column]
    observed = int(values.astype(str).str.len().quantile(0.95)) if len(values) else len(column)
    return min(max(len(column) + 2, observed + 2, 11), 28)


def write_table_sheet(
    writer: pd.ExcelWriter,
    sheet_name: str,
    frame: pd.DataFrame,
    formats: dict[str, object],
) -> None:
    frame.to_excel(writer, sheet_name=sheet_name, index=False)
    worksheet = writer.sheets[sheet_name]
    worksheet.hide_gridlines(2)
    worksheet.freeze_panes(1, 3 if len(frame.columns) > 12 else 0)
    worksheet.autofilter(0, 0, max(len(frame), 1), len(frame.columns) - 1)
    worksheet.set_row(0, 32)
    worksheet.write_row(0, 0, frame.columns.tolist(), formats["header"])

    percentage_columns = {"refund_rate_proxy", "chargeback_rate_proxy", "percentage_of_applications"}
    decimal_columns = {"average_ticket_size", "ubo_ownership_percentage"}
    integer_columns = {
        "years_in_business", "expected_monthly_tpv", "expected_monthly_transaction_count",
        "fulfillment_delay_days", "merchant_risk_score", "case_count", "priority",
    }
    wrap_columns = {"all_reason_codes", "recommended_action", "description", "rule"}
    for index, column in enumerate(frame.columns):
        cell_format = None
        if column in percentage_columns:
            cell_format = formats["percentage"]
        elif column in decimal_columns:
            cell_format = formats["decimal"]
        elif column in integer_columns:
            cell_format = formats["integer"]
        elif column == "application_date":
            cell_format = formats["date"]
        elif column in wrap_columns:
            cell_format = formats["wrap"]
        worksheet.set_column(index, index, recommended_width(column, frame[column]), cell_format)

    if len(frame) > 0 and "decision_status" in frame.columns:
        status_col = frame.columns.get_loc("decision_status")
        status_formats = {
            "Conditional Approve": writer.book.add_format({"bg_color": "#FFF2CC", "font_color": "#7F6000", "bold": True}),
            "Approve": writer.book.add_format({"bg_color": "#E2F0D9", "font_color": "#375623", "bold": True}),
            "Manual Review": writer.book.add_format({"bg_color": "#FCE4D6", "font_color": "#843C0C", "bold": True}),
            "Reject": writer.book.add_format({"bg_color": "#F4CCCC", "font_color": "#9C0006", "bold": True}),
        }
        from xlsxwriter.utility import xl_col_to_name
        column_letter = xl_col_to_name(status_col)
        for status, status_format in status_formats.items():
            worksheet.conditional_format(1, status_col, len(frame), status_col, {"type": "formula", "criteria": f'=${column_letter}2="{status}"', "format": status_format})
    if len(frame) > 0 and "merchant_risk_score" in frame.columns:
        score_col = frame.columns.get_loc("merchant_risk_score")
        worksheet.conditional_format(1, score_col, len(frame), score_col, {"type": "3_color_scale", "min_color": "#63BE7B", "mid_color": "#FFEB84", "max_color": "#F8696B"})


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Missing decision workbook: {INPUT_FILE}. Run notebooks/02_run_decision_engine.py first."
        )

    merchant_applications = pd.read_excel(INPUT_FILE, sheet_name="Merchant Applications", dtype={"mcc_code": "string"})
    decisions = pd.read_excel(INPUT_FILE, sheet_name="Decision Engine Output", dtype={"mcc_code": "string"})
    reason_summary = pd.read_excel(INPUT_FILE, sheet_name="Reason Code Summary")
    policy_rules = pd.read_excel(INPUT_FILE, sheet_name="Policy Rules")
    methodology = pd.read_excel(INPUT_FILE, sheet_name="Methodology")
    summaries = build_summaries(decisions, reason_summary)

    priority_order = pd.CategoricalDtype(["Urgent", "High", "Normal", "Low"], ordered=True)
    decisions["sla_priority"] = decisions["sla_priority"].astype(priority_order)
    manual_review = decisions[decisions["decision_status"] == "Manual Review"].sort_values(
        ["sla_priority", "merchant_risk_score"], ascending=[True, False]
    )
    decisions["sla_priority"] = decisions["sla_priority"].astype(str)
    manual_review["sla_priority"] = manual_review["sla_priority"].astype(str)
    rejected = decisions[decisions["decision_status"] == "Reject"].sort_values("merchant_risk_score", ascending=False)
    conditional = decisions[decisions["decision_status"] == "Conditional Approve"].sort_values("merchant_risk_score", ascending=False)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(
        OUTPUT_FILE,
        engine="xlsxwriter",
        datetime_format="yyyy-mm-dd",
        date_format="yyyy-mm-dd",
        engine_kwargs={"options": {"strings_to_urls": False, "nan_inf_to_errors": True}},
    ) as writer:
        formats = create_formats(writer.book)
        write_dashboard(writer, decisions, summaries, formats)
        write_table_sheet(writer, "Merchant Applications", merchant_applications, formats)
        write_table_sheet(writer, "Decision Engine Output", decisions, formats)
        write_table_sheet(writer, "Manual Review Queue", manual_review, formats)
        write_table_sheet(writer, "Rejected Merchants", rejected, formats)
        write_table_sheet(writer, "Conditional Approvals", conditional, formats)
        write_table_sheet(writer, "Reason Code Summary", reason_summary, formats)
        write_table_sheet(writer, "Policy Rules", policy_rules, formats)
        write_table_sheet(writer, "Methodology", methodology, formats)

    print("Merchant onboarding dashboard generated successfully.")
    print(f"Saved to: {OUTPUT_FILE}")
    print("Dashboard is the first worksheet.")


if __name__ == "__main__":
    main()
