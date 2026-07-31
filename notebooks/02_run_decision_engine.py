"""Run the rule-based merchant onboarding decision engine and create an Excel output."""

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "data" / "synthetic_merchant_applications.csv"
OUTPUT_FILE = PROJECT_ROOT / "outputs" / "merchant_decision_output.xlsx"

INPUT_COLUMNS = [
    "application_id",
    "merchant_id",
    "merchant_name",
    "application_date",
    "legal_entity_type",
    "registration_country",
    "operating_country",
    "years_in_business",
    "business_category",
    "mcc_code",
    "mcc_category",
    "business_model",
    "website_url_status",
    "website_business_match",
    "expected_monthly_tpv",
    "average_ticket_size",
    "expected_monthly_transaction_count",
    "cross_border_payment_flag",
    "card_not_present_flag",
    "refund_rate_proxy",
    "chargeback_rate_proxy",
    "fulfillment_delay_days",
    "high_risk_product_flag",
    "business_license_provided",
    "ubo_identified",
    "ubo_ownership_percentage",
    "director_id_verified",
    "bank_account_verified",
    "source_of_funds_verified",
    "business_purpose_clear",
    "sanctions_hit",
    "pep_flag",
    "adverse_media_flag",
    "previous_processor_terminated",
    "restricted_business_flag",
    "prohibited_business_flag",
    "high_risk_country_exposure",
]

OUTPUT_COLUMNS = [
    "merchant_risk_score",
    "risk_band",
    "decision_status",
    "primary_reason_code",
    "all_reason_codes",
    "recommended_action",
    "review_queue",
    "sla_priority",
]

REASON_DESCRIPTIONS = {
    "SANCTIONS_HIT": "Synthetic sanctions screening hit; hard-stop reject rule.",
    "PROHIBITED_BUSINESS": "Activity is prohibited under the simplified policy.",
    "RESTRICTED_BUSINESS": "Restricted activity requires escalation or specialist review.",
    "UBO_NOT_IDENTIFIED": "Ultimate beneficial owner has not been identified.",
    "DOC_MISSING": "One or more KYB/KYC verification items are incomplete.",
    "WEBSITE_MISMATCH": "Website is inactive/missing or inconsistent with the declared business.",
    "HIGH_RISK_MCC": "MCC/product exposure is classified as elevated risk.",
    "HIGH_TPV_EXPOSURE": "Expected monthly TPV is at or above 750,000.",
    "HIGH_CHARGEBACK_PROXY": "Chargeback-rate proxy is at or above 1.5%.",
    "HIGH_REFUND_PROXY": "Refund-rate proxy is at or above 6.0%.",
    "ADVERSE_MEDIA": "Synthetic adverse-media indicator is present.",
    "PEP_FLAG": "Synthetic PEP indicator is present.",
    "HIGH_RISK_COUNTRY": "Elevated jurisdiction-exposure indicator is present.",
    "PROCESSOR_TERMINATION": "Previous processor termination is declared.",
    "FULFILLMENT_RISK": "Expected fulfillment delay exceeds 45 days.",
    "CLEAN_LOW_RISK": "No material policy, KYB, screening, website, or payment red flag.",
}


def validate_input(df: pd.DataFrame) -> None:
    missing = [column for column in INPUT_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Input dataset is missing required columns: {missing}")
    if len(df) != 500:
        raise ValueError(f"Expected 500 merchant applications, found {len(df)}")
    if df["application_id"].duplicated().any():
        raise ValueError("application_id must be unique")


def calculate_score(row: pd.Series) -> int:
    """Calculate an auxiliary 0-100 score; final decisions use separate policy rules."""
    score = 0

    if row["mcc_category"] == "Higher Risk":
        score += 12
    elif row["mcc_category"] == "Restricted":
        score += 22
    elif row["mcc_category"] == "Prohibited":
        score += 35
    if row["high_risk_product_flag"] == "Yes":
        score += 7
    if row["high_risk_country_exposure"] == "Yes":
        score += 12
    if row["previous_processor_terminated"] == "Yes":
        score += 10

    if row["expected_monthly_tpv"] >= 1_500_000:
        score += 10
    elif row["expected_monthly_tpv"] >= 750_000:
        score += 7
    elif row["expected_monthly_tpv"] >= 400_000:
        score += 4
    if row["cross_border_payment_flag"] == "Yes":
        score += 3
    if row["card_not_present_flag"] == "Yes":
        score += 3
    if row["refund_rate_proxy"] >= 0.10:
        score += 12
    elif row["refund_rate_proxy"] >= 0.06:
        score += 8
    elif row["refund_rate_proxy"] >= 0.04:
        score += 4
    if row["chargeback_rate_proxy"] >= 0.03:
        score += 15
    elif row["chargeback_rate_proxy"] >= 0.015:
        score += 10
    elif row["chargeback_rate_proxy"] >= 0.01:
        score += 5
    if row["fulfillment_delay_days"] > 45:
        score += 5

    if row["business_license_provided"] == "No":
        score += 10
    if row["ubo_identified"] == "No":
        score += 12
    if row["director_id_verified"] == "No":
        score += 6
    if row["bank_account_verified"] == "No":
        score += 6
    if row["source_of_funds_verified"] == "No":
        score += 7
    if row["business_purpose_clear"] == "No":
        score += 6
    if row["website_url_status"] in {"Inactive", "Missing"}:
        score += 8
    if row["website_business_match"] == "No":
        score += 8

    if row["sanctions_hit"] == "Yes":
        score += 50
    if row["pep_flag"] == "Yes":
        score += 12
    if row["adverse_media_flag"] == "Yes":
        score += 14
    if row["restricted_business_flag"] == "Yes":
        score += 18
    if row["prohibited_business_flag"] == "Yes":
        score += 35

    return int(min(score, 100))


def risk_band(row: pd.Series) -> str:
    if row["sanctions_hit"] == "Yes" or row["prohibited_business_flag"] == "Yes":
        return "Critical"
    score = row["merchant_risk_score"]
    if score < 20:
        return "Low"
    if score < 40:
        return "Medium"
    if score < 65:
        return "High"
    return "Critical"


def reason_codes(row: pd.Series) -> list[str]:
    codes: list[str] = []
    if row["sanctions_hit"] == "Yes":
        codes.append("SANCTIONS_HIT")
    if row["prohibited_business_flag"] == "Yes":
        codes.append("PROHIBITED_BUSINESS")
    if row["restricted_business_flag"] == "Yes":
        codes.append("RESTRICTED_BUSINESS")
    if row["ubo_identified"] == "No":
        codes.append("UBO_NOT_IDENTIFIED")

    documentation_fields = [
        "business_license_provided",
        "director_id_verified",
        "bank_account_verified",
        "source_of_funds_verified",
        "business_purpose_clear",
    ]
    if any(row[field] == "No" for field in documentation_fields):
        codes.append("DOC_MISSING")
    if row["website_url_status"] in {"Inactive", "Missing"} or row["website_business_match"] == "No":
        codes.append("WEBSITE_MISMATCH")
    if row["mcc_category"] in {"Higher Risk", "Restricted", "Prohibited"} or row["high_risk_product_flag"] == "Yes":
        codes.append("HIGH_RISK_MCC")
    if row["expected_monthly_tpv"] >= 750_000:
        codes.append("HIGH_TPV_EXPOSURE")
    if row["chargeback_rate_proxy"] >= 0.015:
        codes.append("HIGH_CHARGEBACK_PROXY")
    if row["refund_rate_proxy"] >= 0.06:
        codes.append("HIGH_REFUND_PROXY")
    if row["adverse_media_flag"] == "Yes":
        codes.append("ADVERSE_MEDIA")
    if row["pep_flag"] == "Yes":
        codes.append("PEP_FLAG")
    if row["high_risk_country_exposure"] == "Yes":
        codes.append("HIGH_RISK_COUNTRY")
    if row["previous_processor_terminated"] == "Yes":
        codes.append("PROCESSOR_TERMINATION")
    if row["fulfillment_delay_days"] > 45:
        codes.append("FULFILLMENT_RISK")
    return codes or ["CLEAN_LOW_RISK"]


def make_decision(row: pd.Series) -> tuple[str, str, str, str]:
    """Return decision status, action, queue, and SLA using ordered policy rules."""
    website_issue = (
        row["website_url_status"] in {"Inactive", "Missing"}
        or row["website_business_match"] == "No"
    )
    core_kyb_gap = (
        row["business_license_provided"] == "No" or row["ubo_identified"] == "No"
    )
    non_core_gap = any(
        row[field] == "No"
        for field in [
            "director_id_verified",
            "bank_account_verified",
            "source_of_funds_verified",
            "business_purpose_clear",
        ]
    )
    financial_crime_flag = any(
        row[field] == "Yes"
        for field in [
            "pep_flag",
            "adverse_media_flag",
            "high_risk_country_exposure",
            "previous_processor_terminated",
        ]
    )
    high_risk_mcc = (
        row["mcc_category"] in {"Higher Risk", "Restricted", "Prohibited"}
        or row["high_risk_product_flag"] == "Yes"
    )
    high_tpv = row["expected_monthly_tpv"] >= 750_000
    high_chargeback = row["chargeback_rate_proxy"] >= 0.015
    severe_chargeback = row["chargeback_rate_proxy"] >= 0.03
    high_refund = row["refund_rate_proxy"] >= 0.06
    severe_refund = row["refund_rate_proxy"] >= 0.10
    long_fulfillment = row["fulfillment_delay_days"] > 45

    hard_stop = row["sanctions_hit"] == "Yes" or row["prohibited_business_flag"] == "Yes"
    restricted_additional_red_flag = (
        core_kyb_gap
        or website_issue
        or financial_crime_flag
        or severe_chargeback
        or severe_refund
        or (high_risk_mcc and high_tpv)
    )

    if hard_stop or (
        row["restricted_business_flag"] == "Yes" and restricted_additional_red_flag
    ):
        return (
            "Reject",
            "Decline the application, document the policy rationale, and retain an audit trail.",
            "Senior Escalation",
            "Urgent",
        )

    mandatory_manual_review = (
        row["restricted_business_flag"] == "Yes"
        or core_kyb_gap
        or website_issue
        or financial_crime_flag
        or (high_risk_mcc and high_tpv)
        or severe_chargeback
        or severe_refund
        or (high_chargeback and high_refund)
        or (long_fulfillment and high_risk_mcc)
    )
    if mandatory_manual_review:
        if financial_crime_flag:
            queue = "Financial Crime Review"
            action = "Hold onboarding pending financial-crime screening review and evidence resolution."
        elif core_kyb_gap or website_issue:
            queue = "KYB Review"
            action = "Hold onboarding pending KYB evidence and website/business verification."
        else:
            queue = "Payment Risk Review"
            action = "Hold onboarding pending MCC, payment-exposure, and control review."
        priority = "Urgent" if severe_chargeback or severe_refund else "High"
        return "Manual Review", action, queue, priority

    conditional_trigger = (
        non_core_gap
        or high_chargeback
        or high_refund
        or high_risk_mcc
        or high_tpv
        or long_fulfillment
    )
    if conditional_trigger:
        if non_core_gap and not (high_chargeback or high_refund or high_risk_mcc or high_tpv):
            queue = "KYB Review"
            action = "Approve conditionally subject to completion of non-core evidence before full activation."
        else:
            queue = "Payment Risk Review"
            action = "Approve conditionally with proportionate limits, monitoring, or reserve controls."
        return "Conditional Approve", action, queue, "Normal"

    return (
        "Approve",
        "Proceed through standard merchant onboarding and routine monitoring controls.",
        "Auto Approval",
        "Low",
    )


def run_engine(df: pd.DataFrame) -> pd.DataFrame:
    decisions = df.copy()
    decisions["merchant_risk_score"] = decisions.apply(calculate_score, axis=1)
    decisions["risk_band"] = decisions.apply(risk_band, axis=1)

    code_lists = decisions.apply(reason_codes, axis=1)
    decisions["primary_reason_code"] = code_lists.str[0]
    decisions["all_reason_codes"] = code_lists.apply(lambda values: "; ".join(values))

    decision_values = decisions.apply(make_decision, axis=1, result_type="expand")
    decision_values.columns = [
        "decision_status",
        "recommended_action",
        "review_queue",
        "sla_priority",
    ]
    decisions = pd.concat([decisions, decision_values], axis=1)
    decisions = decisions[INPUT_COLUMNS + OUTPUT_COLUMNS]
    return decisions


def build_reason_summary(decisions: pd.DataFrame) -> pd.DataFrame:
    exploded = decisions["all_reason_codes"].str.split("; ").explode()
    summary = exploded.value_counts().rename_axis("reason_code").reset_index(name="case_count")
    summary["percentage_of_applications"] = summary["case_count"] / len(decisions)
    summary["description"] = summary["reason_code"].map(REASON_DESCRIPTIONS)
    return summary


def policy_rules() -> pd.DataFrame:
    return pd.DataFrame(
        [
            (1, "sanctions_hit = Yes", "Reject", "Senior Escalation", "Urgent"),
            (2, "prohibited_business_flag = Yes", "Reject", "Senior Escalation", "Urgent"),
            (3, "restricted business + material additional red flag", "Reject", "Senior Escalation", "Urgent"),
            (4, "restricted business without an additional reject trigger", "Manual Review", "Payment Risk Review", "High"),
            (5, "UBO not identified or business licence missing", "Manual Review", "KYB Review", "High"),
            (6, "website inactive/missing or business mismatch", "Manual Review", "KYB Review", "High"),
            (7, "PEP, adverse media, high-risk country, or prior processor termination", "Manual Review", "Financial Crime Review", "High"),
            (8, "high-risk MCC/product + expected monthly TPV >= 750,000", "Manual Review", "Payment Risk Review", "High"),
            (9, "severe or combined payment-risk proxies", "Manual Review", "Payment Risk Review", "High / Urgent"),
            (10, "limited document or elevated payment-risk concern", "Conditional Approve", "KYB / Payment Risk Review", "Normal"),
            (11, "complete application with no material red flags", "Approve", "Auto Approval", "Low"),
        ],
        columns=["priority", "rule", "decision_outcome", "review_queue", "sla_priority"],
    )


def methodology() -> pd.DataFrame:
    return pd.DataFrame(
        [
            ("Purpose", "Transparent rule-based merchant onboarding triage using synthetic data only."),
            ("Application intake", "Merchant identity, entity, country, category, MCC, business model, website, and expected payment activity."),
            ("KYB / KYC checks", "Business licence, UBO, director identity, bank account, source of funds, and business purpose."),
            ("Screening", "Synthetic sanctions, PEP, adverse-media, previous-processor, restricted/prohibited-business, and country indicators."),
            ("Payment exposure", "TPV, average ticket, transaction count, cross-border/CNP flags, refund/chargeback proxies, and fulfillment delay."),
            ("Risk score", "Auxiliary additive indicator capped at 100; not the sole decision factor."),
            ("Risk bands", "Low 0-19; Medium 20-39; High 40-64; Critical 65-100 or a sanctions/prohibited hard stop."),
            ("Decision priority", "Reject hard stops first, then mandatory manual review, conditional approval, and standard approval."),
            ("Reason codes", "Ordered codes provide a concise, auditable explanation of each decision."),
            ("Limitations", "No real data or live screening integrations; simplified demonstration; not a production risk engine."),
        ],
        columns=["component", "description"],
    )


def create_formats(workbook: object) -> dict[str, object]:
    return {
        "title": workbook.add_format(
            {"bold": True, "font_size": 18, "font_color": "#FFFFFF", "bg_color": "#17365D", "valign": "vcenter"}
        ),
        "subtitle": workbook.add_format(
            {"font_size": 10, "font_color": "#5B6573", "italic": True, "text_wrap": True}
        ),
        "section": workbook.add_format(
            {"bold": True, "font_size": 11, "font_color": "#FFFFFF", "bg_color": "#2F75B5", "valign": "vcenter"}
        ),
        "header": workbook.add_format(
            {"bold": True, "font_color": "#FFFFFF", "bg_color": "#4472C4", "align": "center", "valign": "vcenter", "text_wrap": True, "border": 0}
        ),
        "kpi_label": workbook.add_format(
            {"bold": True, "font_color": "#FFFFFF", "bg_color": "#5B9BD5", "align": "center", "valign": "vcenter"}
        ),
        "kpi_value": workbook.add_format(
            {"bold": True, "font_size": 16, "font_color": "#17365D", "bg_color": "#EAF2F8", "align": "center", "valign": "vcenter", "border": 1, "border_color": "#B4C6E7"}
        ),
        "kpi_pct": workbook.add_format(
            {"bold": True, "font_size": 16, "font_color": "#17365D", "bg_color": "#EAF2F8", "align": "center", "valign": "vcenter", "border": 1, "border_color": "#B4C6E7", "num_format": "0.0%"}
        ),
        "kpi_score": workbook.add_format(
            {"bold": True, "font_size": 16, "font_color": "#17365D", "bg_color": "#EAF2F8", "align": "center", "valign": "vcenter", "border": 1, "border_color": "#B4C6E7", "num_format": "0.0"}
        ),
        "integer": workbook.add_format({"num_format": "#,##0"}),
        "decimal": workbook.add_format({"num_format": "#,##0.00"}),
        "percentage": workbook.add_format({"num_format": "0.0%"}),
        "date": workbook.add_format({"num_format": "yyyy-mm-dd"}),
        "wrap": workbook.add_format({"text_wrap": True, "valign": "top"}),
        "note": workbook.add_format({"font_color": "#5B6573", "text_wrap": True, "valign": "top"}),
    }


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
    sample_lengths = values.astype(str).str.len()
    observed = int(sample_lengths.quantile(0.95)) if not sample_lengths.empty else len(column)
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
        "years_in_business",
        "expected_monthly_tpv",
        "expected_monthly_transaction_count",
        "fulfillment_delay_days",
        "merchant_risk_score",
        "case_count",
        "priority",
    }
    date_columns = {"application_date"}
    wrap_columns = {"all_reason_codes", "recommended_action", "description", "rule"}

    for index, column in enumerate(frame.columns):
        cell_format = None
        if column in percentage_columns:
            cell_format = formats["percentage"]
        elif column in decimal_columns:
            cell_format = formats["decimal"]
        elif column in integer_columns:
            cell_format = formats["integer"]
        elif column in date_columns:
            cell_format = formats["date"]
        elif column in wrap_columns:
            cell_format = formats["wrap"]
        worksheet.set_column(index, index, recommended_width(column, frame[column]), cell_format)

    if len(frame) > 0 and "decision_status" in frame.columns:
        status_col = frame.columns.get_loc("decision_status")
        colors = {
            "Conditional Approve": ("#FFF2CC", "#7F6000"),
            "Approve": ("#E2F0D9", "#375623"),
            "Manual Review": ("#FCE4D6", "#843C0C"),
            "Reject": ("#F4CCCC", "#9C0006"),
        }
        for status, (background, font_color) in colors.items():
            column_letter = chr(ord("A") + status_col) if status_col < 26 else None
            if column_letter is None:
                from xlsxwriter.utility import xl_col_to_name
                column_letter = xl_col_to_name(status_col)
            worksheet.conditional_format(
                1,
                status_col,
                len(frame),
                status_col,
                {"type": "formula", "criteria": f'=${column_letter}2="{status}"', "format": writer.book.add_format({"bg_color": background, "font_color": font_color, "bold": True})},
            )

    if len(frame) > 0 and "merchant_risk_score" in frame.columns:
        score_col = frame.columns.get_loc("merchant_risk_score")
        worksheet.conditional_format(
            1,
            score_col,
            len(frame),
            score_col,
            {"type": "3_color_scale", "min_color": "#63BE7B", "mid_color": "#FFEB84", "max_color": "#F8696B"},
        )


def write_executive_summary(
    writer: pd.ExcelWriter,
    decisions: pd.DataFrame,
    reason_summary: pd.DataFrame,
    formats: dict[str, object],
) -> None:
    workbook = writer.book
    worksheet = workbook.add_worksheet("Executive Summary")
    writer.sheets["Executive Summary"] = worksheet
    worksheet.hide_gridlines(2)
    worksheet.set_zoom(90)
    worksheet.set_column("A:A", 3)
    worksheet.set_column("B:M", 14)
    worksheet.set_row(1, 30)
    worksheet.merge_range("B2:M2", "Merchant Onboarding & KYC/KYB Risk Decision Workflow", formats["title"])
    worksheet.merge_range(
        "B3:M3",
        "Synthetic portfolio | Transparent rule-based decisions | Risk score is an auxiliary indicator",
        formats["subtitle"],
    )

    total = len(decisions)
    approved = int((decisions["decision_status"] == "Approve").sum())
    conditional = int((decisions["decision_status"] == "Conditional Approve").sum())
    manual = int((decisions["decision_status"] == "Manual Review").sum())
    rejected = int((decisions["decision_status"] == "Reject").sum())
    high_priority = int(decisions["sla_priority"].isin(["High", "Urgent"]).sum())
    kpis = [
        ("Total Applications", total, False),
        ("Approved", approved, False),
        ("Conditional", conditional, False),
        ("Manual Review", manual, False),
        ("Rejected", rejected, False),
        ("Approval Rate", (approved + conditional) / total, True),
        ("Average Risk Score", float(decisions["merchant_risk_score"].mean()), "score"),
        ("High Priority Cases", high_priority, False),
    ]
    card_ranges = [
        ("B5:C5", "B6:C7"),
        ("D5:E5", "D6:E7"),
        ("F5:G5", "F6:G7"),
        ("H5:I5", "H6:I7"),
        ("J5:K5", "J6:K7"),
        ("B9:C9", "B10:C11"),
        ("D9:E9", "D10:E11"),
        ("F9:G9", "F10:G11"),
    ]
    for (label, value, value_kind), (label_range, value_range) in zip(kpis, card_ranges):
        worksheet.merge_range(label_range, label, formats["kpi_label"])
        value_format = formats["kpi_pct"] if value_kind is True else formats["kpi_score"] if value_kind == "score" else formats["kpi_value"]
        worksheet.merge_range(value_range, value, value_format)

    worksheet.merge_range("B14:E14", "Decision Outcomes", formats["section"])
    worksheet.write_row("B15", ["Decision Status", "Applications", "Rate"], formats["header"])
    decision_order = ["Approve", "Conditional Approve", "Manual Review", "Reject"]
    for row_number, status in enumerate(decision_order, start=15):
        count = int((decisions["decision_status"] == status).sum())
        worksheet.write(row_number, 1, status)
        worksheet.write_number(row_number, 2, count, formats["integer"])
        worksheet.write_number(row_number, 3, count / total, formats["percentage"])

    worksheet.merge_range("G14:J14", "Risk Bands", formats["section"])
    worksheet.write_row("G15", ["Risk Band", "Applications", "Rate"], formats["header"])
    for row_number, band in enumerate(["Low", "Medium", "High", "Critical"], start=15):
        count = int((decisions["risk_band"] == band).sum())
        worksheet.write(row_number, 6, band)
        worksheet.write_number(row_number, 7, count, formats["integer"])
        worksheet.write_number(row_number, 8, count / total, formats["percentage"])

    worksheet.merge_range("B22:J22", "Top Reason Codes", formats["section"])
    worksheet.write_row("B23", ["Reason Code", "Cases", "Share of Applications", "Description"], formats["header"])
    for excel_row, (_, item) in enumerate(reason_summary.head(8).iterrows(), start=23):
        worksheet.write(excel_row, 1, item["reason_code"])
        worksheet.write_number(excel_row, 2, int(item["case_count"]), formats["integer"])
        worksheet.write_number(excel_row, 3, float(item["percentage_of_applications"]), formats["percentage"])
        worksheet.write(excel_row, 4, item["description"], formats["wrap"])
    worksheet.set_column("B:B", 25)
    worksheet.set_column("C:C", 13)
    worksheet.set_column("D:D", 20)
    worksheet.set_column("E:E", 55)
    worksheet.set_row(32, 30)
    worksheet.merge_range(
        "B34:J35",
        "Important: this workbook contains synthetic data and a simplified rule-based workflow. It has no live sanctions, PEP, adverse-media, company-registry, identity, or payment-data integration and is not a production risk engine.",
        formats["note"],
    )
    worksheet.freeze_panes(4, 1)


def export_workbook(applications: pd.DataFrame, decisions: pd.DataFrame) -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    reason_summary = build_reason_summary(decisions)
    manual_review = decisions[decisions["decision_status"] == "Manual Review"].sort_values(
        ["sla_priority", "merchant_risk_score"], ascending=[True, False]
    )
    rejected = decisions[decisions["decision_status"] == "Reject"].sort_values(
        "merchant_risk_score", ascending=False
    )
    conditional = decisions[decisions["decision_status"] == "Conditional Approve"].sort_values(
        "merchant_risk_score", ascending=False
    )

    with pd.ExcelWriter(
        OUTPUT_FILE,
        engine="xlsxwriter",
        datetime_format="yyyy-mm-dd",
        date_format="yyyy-mm-dd",
        engine_kwargs={"options": {"strings_to_urls": False, "nan_inf_to_errors": True}},
    ) as writer:
        formats = create_formats(writer.book)
        write_executive_summary(writer, decisions, reason_summary, formats)
        write_table_sheet(writer, "Merchant Applications", applications, formats)
        write_table_sheet(writer, "Decision Engine Output", decisions, formats)
        write_table_sheet(writer, "Manual Review Queue", manual_review, formats)
        write_table_sheet(writer, "Rejected Merchants", rejected, formats)
        write_table_sheet(writer, "Conditional Approvals", conditional, formats)
        write_table_sheet(writer, "Reason Code Summary", reason_summary, formats)
        write_table_sheet(writer, "Policy Rules", policy_rules(), formats)
        write_table_sheet(writer, "Methodology", methodology(), formats)


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Missing input file: {INPUT_FILE}. Run notebooks/01_generate_merchant_applications.py first."
        )
    applications = pd.read_csv(
        INPUT_FILE,
        dtype={"application_id": "string", "merchant_id": "string", "mcc_code": "string"},
        parse_dates=["application_date"],
    )
    validate_input(applications)
    decisions = run_engine(applications)
    export_workbook(applications, decisions)

    counts = decisions["decision_status"].value_counts().reindex(
        ["Approve", "Conditional Approve", "Manual Review", "Reject"], fill_value=0
    )
    print("Merchant decision engine completed successfully.")
    print(f"Saved to: {OUTPUT_FILE}")
    for status, count in counts.items():
        print(f"- {status}: {int(count)}")


if __name__ == "__main__":
    main()
