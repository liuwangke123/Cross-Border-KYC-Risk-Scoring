from pathlib import Path
import pandas as pd


# -----------------------------
# Project paths
# -----------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

INPUT_FILE = DATA_DIR / "synthetic_clients.csv"
OUTPUT_FILE = OUTPUTS_DIR / "risk_dashboard.xlsx"


# -----------------------------
# Load data
# -----------------------------
df = pd.read_csv(INPUT_FILE)

# Analytical subsets
edd_cases = df[df["risk_level"] == "EDD Required"].copy()
high_risk_cases = df[df["risk_level"].isin(["High", "EDD Required"])].copy()
documentation_gaps = df[
    (df["documentation_complete"] == "No")
    | (df["source_of_funds_verified"] == "No")
    | (df["business_purpose_clear"] == "No")
].copy()

# -----------------------------
# Summary metrics
# -----------------------------
total_clients = len(df)
low_clients = int((df["risk_level"] == "Low").sum())
medium_clients = int((df["risk_level"] == "Medium").sum())
high_clients = int((df["risk_level"] == "High").sum())
edd_clients = int((df["risk_level"] == "EDD Required").sum())
documentation_gap_clients = int(len(documentation_gaps))
screening_hit_clients = int(
    (
        (df["pep_flag"] == "Yes")
        | (df["sanctions_hit"] == "Yes")
        | (df["adverse_news_flag"] == "Yes")
    ).sum()
)
avg_score = round(df["total_risk_score"].mean(), 2)

risk_distribution = (
    df["risk_level"]
    .value_counts()
    .reindex(["Low", "Medium", "High", "EDD Required"])
    .fillna(0)
    .astype(int)
    .reset_index()
)
risk_distribution.columns = ["Risk Level", "Client Count"]
risk_distribution["Percentage"] = risk_distribution["Client Count"] / total_clients

top_high_risk_sectors = (
    high_risk_cases.groupby("sector")
    .size()
    .reset_index(name="High or EDD Clients")
    .sort_values("High or EDD Clients", ascending=False)
    .head(6)
)

top_high_risk_jurisdictions = (
    high_risk_cases.groupby("registration_jurisdiction")
    .size()
    .reset_index(name="High or EDD Clients")
    .sort_values("High or EDD Clients", ascending=False)
    .head(6)
)

documentation_gap_summary = pd.DataFrame(
    {
        "Gap Type": [
            "KYC documentation incomplete",
            "Source of funds not verified",
            "Business purpose unclear",
        ],
        "Client Count": [
            int((df["documentation_complete"] == "No").sum()),
            int((df["source_of_funds_verified"] == "No").sum()),
            int((df["business_purpose_clear"] == "No").sum()),
        ],
    }
)

screening_summary = pd.DataFrame(
    {
        "Screening Indicator": [
            "PEP flag",
            "Sanctions hit",
            "Adverse news",
        ],
        "Client Count": [
            int((df["pep_flag"] == "Yes").sum()),
            int((df["sanctions_hit"] == "Yes").sum()),
            int((df["adverse_news_flag"] == "Yes").sum()),
        ],
    }
)

methodology = pd.DataFrame(
    {
        "Risk Dimension": [
            "Jurisdiction Risk",
            "Sector Risk",
            "Ownership Complexity Risk",
            "Transaction Behaviour Risk",
            "Screening Risk",
            "Documentation Risk",
        ],
        "Weight": ["20%", "15%", "15%", "20%", "20%", "10%"],
        "Description": [
            "Registration jurisdiction, operating region and high-risk country exposure.",
            "Inherent risk from the client's sector.",
            "Ownership layers and whether the ultimate beneficial owner is identified.",
            "Expected transaction amount, transaction frequency, counterparty concentration and anomaly score.",
            "PEP flag, sanctions screening hit and adverse news indicator.",
            "Completeness of KYC documents, source of funds verification and business purpose clarity.",
        ],
    }
)

# Keep dashboard case table concise
dashboard_cases = high_risk_cases[
    [
        "client_id",
        "client_name",
        "registration_jurisdiction",
        "sector",
        "product_type",
        "pep_flag",
        "sanctions_hit",
        "adverse_news_flag",
        "documentation_complete",
        "total_risk_score",
        "risk_level",
        "recommended_action",
    ]
].sort_values("total_risk_score", ascending=False).head(10)


# -----------------------------
# Export to Excel
# -----------------------------
with pd.ExcelWriter(OUTPUT_FILE, engine="xlsxwriter") as writer:
    workbook = writer.book

    # -----------------------------
    # Formats
    # -----------------------------
    title_fmt = workbook.add_format(
        {
            "bold": True,
            "font_size": 20,
            "font_color": "white",
            "bg_color": "#1F4E78",
            "align": "left",
            "valign": "vcenter",
        }
    )

    subtitle_fmt = workbook.add_format(
        {
            "italic": True,
            "font_size": 10,
            "font_color": "#666666",
        }
    )

    kpi_label_fmt = workbook.add_format(
        {
            "bold": True,
            "font_size": 10,
            "font_color": "white",
            "bg_color": "#5B9BD5",
            "align": "center",
            "border": 1,
        }
    )

    kpi_value_fmt = workbook.add_format(
        {
            "bold": True,
            "font_size": 18,
            "font_color": "#1F4E78",
            "align": "center",
            "border": 1,
        }
    )

    section_fmt = workbook.add_format(
        {
            "bold": True,
            "font_size": 12,
            "font_color": "white",
            "bg_color": "#1F4E78",
            "border": 1,
        }
    )

    header_fmt = workbook.add_format(
        {
            "bold": True,
            "bg_color": "#D9EAF7",
            "border": 1,
            "align": "center",
            "valign": "vcenter",
        }
    )

    body_fmt = workbook.add_format(
        {
            "border": 1,
            "valign": "top",
        }
    )

    int_fmt = workbook.add_format(
        {
            "border": 1,
            "num_format": "#,##0",
            "valign": "top",
        }
    )

    pct_fmt = workbook.add_format(
        {
            "border": 1,
            "num_format": "0.0%",
            "valign": "top",
        }
    )

    score_fmt = workbook.add_format(
        {
            "border": 1,
            "num_format": "0.00",
            "valign": "top",
        }
    )

    note_fmt = workbook.add_format(
        {
            "text_wrap": True,
            "font_color": "#666666",
            "valign": "top",
        }
    )

    # -----------------------------
    # Data sheets
    # -----------------------------
    risk_distribution.to_excel(writer, sheet_name="Data Tables", index=False, startrow=0)
    top_high_risk_sectors.to_excel(writer, sheet_name="Data Tables", index=False, startrow=8)
    top_high_risk_jurisdictions.to_excel(writer, sheet_name="Data Tables", index=False, startrow=18)
    documentation_gap_summary.to_excel(writer, sheet_name="Data Tables", index=False, startrow=28)
    screening_summary.to_excel(writer, sheet_name="Data Tables", index=False, startrow=36)

    df.to_excel(writer, sheet_name="Client Risk Register", index=False)
    edd_cases.to_excel(writer, sheet_name="EDD Cases", index=False)
    high_risk_cases.to_excel(writer, sheet_name="High Risk Cases", index=False)
    documentation_gaps.to_excel(writer, sheet_name="Documentation Gaps", index=False)
    methodology.to_excel(writer, sheet_name="Methodology", index=False)

    # Dashboard sheet
    dashboard = workbook.add_worksheet("Dashboard")
    writer.sheets["Dashboard"] = dashboard

    # Put Dashboard as first sheet
    dashboard.activate()

    # -----------------------------
    # Dashboard layout
    # -----------------------------
    dashboard.set_zoom(90)
    dashboard.hide_gridlines(2)
    dashboard.set_column("A:A", 3)
    dashboard.set_column("B:C", 18)
    dashboard.set_column("D:E", 18)
    dashboard.set_column("F:G", 18)
    dashboard.set_column("H:I", 18)
    dashboard.set_column("J:L", 20)
    dashboard.set_row(0, 30)
    dashboard.set_row(1, 24)

    dashboard.merge_range("B2:L2", "Cross-Border Client Onboarding & KYC/AML Risk Scoring Dashboard", title_fmt)
    dashboard.merge_range(
        "B3:L3",
        "Synthetic portfolio demonstration | Rule-based client risk scoring | Python + Excel",
        subtitle_fmt,
    )

    # KPI cards
    kpis = [
        ("Total Clients", total_clients),
        ("Low Risk", low_clients),
        ("Medium Risk", medium_clients),
        ("High Risk", high_clients),
        ("EDD Required", edd_clients),
        ("Avg Risk Score", avg_score),
        ("Doc Gap Clients", documentation_gap_clients),
        ("Screening Hits", screening_hit_clients),
    ]

    positions = [
        ("B5", "C5", "B6", "C6"),
        ("D5", "E5", "D6", "E6"),
        ("F5", "G5", "F6", "G6"),
        ("H5", "I5", "H6", "I6"),
        ("J5", "K5", "J6", "K6"),
        ("B8", "C8", "B9", "C9"),
        ("D8", "E8", "D9", "E9"),
        ("F8", "G8", "F9", "G9"),
    ]

    for (label, value), (l1, l2, v1, v2) in zip(kpis, positions):
        dashboard.merge_range(f"{l1}:{l2}", label, kpi_label_fmt)
        dashboard.merge_range(f"{v1}:{v2}", value, kpi_value_fmt)

    # Section labels
    dashboard.merge_range("B12:E12", "Risk Level Distribution", section_fmt)
    dashboard.merge_range("G12:L12", "High-Risk / EDD Concentration", section_fmt)
    dashboard.merge_range("B29:F29", "Documentation & Screening Issues", section_fmt)
    dashboard.merge_range("G29:L29", "Top Escalation Cases", section_fmt)

    # Write dashboard tables
    start_row = 12
    start_col = 1
    dashboard.write_row(start_row, start_col, risk_distribution.columns.tolist(), header_fmt)
    for r, row in enumerate(risk_distribution.itertuples(index=False), start=start_row + 1):
        dashboard.write(r, start_col, row[0], body_fmt)
        dashboard.write_number(r, start_col + 1, row[1], int_fmt)
        dashboard.write_number(r, start_col + 2, row[2], pct_fmt)

    # Documentation and screening issues
    doc_start_row = 29
    doc_start_col = 1
    dashboard.write_row(doc_start_row, doc_start_col, documentation_gap_summary.columns.tolist(), header_fmt)
    for r, row in enumerate(documentation_gap_summary.itertuples(index=False), start=doc_start_row + 1):
        dashboard.write(r, doc_start_col, row[0], body_fmt)
        dashboard.write_number(r, doc_start_col + 1, row[1], int_fmt)

    screen_start_row = 34
    dashboard.write_row(screen_start_row, doc_start_col, screening_summary.columns.tolist(), header_fmt)
    for r, row in enumerate(screening_summary.itertuples(index=False), start=screen_start_row + 1):
        dashboard.write(r, doc_start_col, row[0], body_fmt)
        dashboard.write_number(r, doc_start_col + 1, row[1], int_fmt)

    # Top sectors and jurisdictions
    top_start_row = 13
    dashboard.write_row(top_start_row, 6, ["Sector", "High or EDD Clients"], header_fmt)
    for r, row in enumerate(top_high_risk_sectors.itertuples(index=False), start=top_start_row + 1):
        dashboard.write(r, 6, row[0], body_fmt)
        dashboard.write_number(r, 7, row[1], int_fmt)

    dashboard.write_row(top_start_row, 9, ["Jurisdiction", "High or EDD Clients"], header_fmt)
    for r, row in enumerate(top_high_risk_jurisdictions.itertuples(index=False), start=top_start_row + 1):
        dashboard.write(r, 9, row[0], body_fmt)
        dashboard.write_number(r, 10, row[1], int_fmt)

    # Top escalation cases
    case_start_row = 30
    case_start_col = 6
    case_columns = ["Client ID", "Jurisdiction", "Sector", "Score", "Risk Level", "Action"]
    dashboard.write_row(case_start_row, case_start_col, case_columns, header_fmt)

    for r, row in enumerate(dashboard_cases.itertuples(index=False), start=case_start_row + 1):
        dashboard.write(r, case_start_col, row.client_id, body_fmt)
        dashboard.write(r, case_start_col + 1, row.registration_jurisdiction, body_fmt)
        dashboard.write(r, case_start_col + 2, row.sector, body_fmt)
        dashboard.write_number(r, case_start_col + 3, row.total_risk_score, score_fmt)
        dashboard.write(r, case_start_col + 4, row.risk_level, body_fmt)
        dashboard.write(r, case_start_col + 5, row.recommended_action, body_fmt)

    # -----------------------------
    # Charts
    # -----------------------------
    # Risk distribution chart
    pie_chart = workbook.add_chart({"type": "pie"})
    pie_chart.add_series(
        {
            "name": "Risk Level Distribution",
            "categories": "='Data Tables'!$A$2:$A$5",
            "values": "='Data Tables'!$B$2:$B$5",
            "data_labels": {"percentage": True, "category": True},
        }
    )
    pie_chart.set_title({"name": "Client Risk Level Distribution"})
    pie_chart.set_style(10)
    dashboard.insert_chart("B18", pie_chart, {"x_scale": 1.2, "y_scale": 1.1})

    # Top sector chart
    sector_chart = workbook.add_chart({"type": "column"})
    sector_chart.add_series(
        {
            "name": "High or EDD Clients",
            "categories": "='Data Tables'!$A$10:$A$15",
            "values": "='Data Tables'!$B$10:$B$15",
            "data_labels": {"value": True},
        }
    )
    sector_chart.set_title({"name": "Top High-Risk Sectors"})
    sector_chart.set_y_axis({"major_gridlines": {"visible": False}})
    sector_chart.set_legend({"none": True})
    sector_chart.set_style(10)
    dashboard.insert_chart("G18", sector_chart, {"x_scale": 1.25, "y_scale": 1.1})

    # Documentation gap chart
    doc_chart = workbook.add_chart({"type": "bar"})
    doc_chart.add_series(
        {
            "name": "Documentation Issues",
            "categories": "='Data Tables'!$A$30:$A$32",
            "values": "='Data Tables'!$B$30:$B$32",
            "data_labels": {"value": True},
        }
    )
    doc_chart.set_title({"name": "KYC Documentation Gaps"})
    doc_chart.set_x_axis({"major_gridlines": {"visible": False}})
    doc_chart.set_legend({"none": True})
    doc_chart.set_style(10)
    dashboard.insert_chart("B39", doc_chart, {"x_scale": 1.25, "y_scale": 1.0})

    # -----------------------------
    # Formatting data sheets
    # -----------------------------
    for sheet_name in [
        "Client Risk Register",
        "EDD Cases",
        "High Risk Cases",
        "Documentation Gaps",
    ]:
        ws = writer.sheets[sheet_name]
        ws.freeze_panes(1, 0)
        ws.autofilter(0, 0, max(len(df), 1), len(df.columns) - 1)
        ws.set_column("A:B", 18)
        ws.set_column("C:F", 24)
        ws.set_column("G:J", 18)
        ws.set_column("K:K", 22)
        ws.set_column("L:S", 18)
        ws.set_column("T:AA", 18)
        ws.set_column("AB:AC", 28)

        # Format header row
        for col_num, col_name in enumerate(df.columns):
            ws.write(0, col_num, col_name, header_fmt)

        # Conditional formatting on total risk score
        score_col = df.columns.get_loc("total_risk_score")
        ws.conditional_format(
            1,
            score_col,
            max(len(df), 1),
            score_col,
            {
                "type": "3_color_scale",
                "min_color": "#63BE7B",
                "mid_color": "#FFEB84",
                "max_color": "#F8696B",
            },
        )

    # Methodology sheet
    ws = writer.sheets["Methodology"]
    ws.freeze_panes(1, 0)
    ws.set_column("A:A", 30)
    ws.set_column("B:B", 15)
    ws.set_column("C:C", 100)
    for col_num, col_name in enumerate(methodology.columns):
        ws.write(0, col_num, col_name, header_fmt)

    # Data Tables formatting
    ws = writer.sheets["Data Tables"]
    ws.set_column("A:A", 35)
    ws.set_column("B:C", 22)
    ws.hide()

    # Note
    dashboard.merge_range(
        "B55:L57",
        "Note: This dashboard is based on synthetic data only. It is designed as a portfolio project to demonstrate structured KYC/AML risk scoring, client risk classification, exception identification and management-level reporting.",
        note_fmt,
    )


print("Dashboard workbook generated successfully.")
print(f"Saved to: {OUTPUT_FILE}")
print()
print("Dashboard summary:")
print(f"- Total clients: {total_clients}")
print(f"- High risk clients: {high_clients}")
print(f"- EDD required clients: {edd_clients}")
print(f"- Documentation gap clients: {documentation_gap_clients}")
print(f"- Screening hit clients: {screening_hit_clients}")