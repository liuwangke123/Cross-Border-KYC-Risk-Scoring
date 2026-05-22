from pathlib import Path
import pandas as pd


# -----------------------------
# Project paths
# -----------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

INPUT_FILE = DATA_DIR / "synthetic_clients.csv"
OUTPUT_FILE = OUTPUTS_DIR / "risk_scored_clients.xlsx"


# -----------------------------
# Load data
# -----------------------------
df = pd.read_csv(INPUT_FILE)

required_columns = [
    "client_id",
    "client_name",
    "registration_jurisdiction",
    "operating_region",
    "sector",
    "product_type",
    "expected_monthly_transaction_amount",
    "transaction_frequency",
    "counterparty_concentration",
    "pep_flag",
    "sanctions_hit",
    "adverse_news_flag",
    "documentation_complete",
    "source_of_funds_verified",
    "business_purpose_clear",
    "jurisdiction_risk_score",
    "sector_risk_score",
    "ownership_risk_score",
    "transaction_risk_score",
    "screening_risk_score",
    "documentation_risk_score",
    "total_risk_score",
    "risk_level",
    "recommended_action",
]

missing_columns = [col for col in required_columns if col not in df.columns]
if missing_columns:
    raise ValueError(f"Missing columns in input data: {missing_columns}")


# -----------------------------
# Create analytical subsets
# -----------------------------
edd_cases = df[df["risk_level"] == "EDD Required"].copy()
high_risk_cases = df[df["risk_level"].isin(["High", "EDD Required"])].copy()

documentation_gaps = df[
    (df["documentation_complete"] == "No")
    | (df["source_of_funds_verified"] == "No")
    | (df["business_purpose_clear"] == "No")
].copy()

screening_hits = df[
    (df["pep_flag"] == "Yes")
    | (df["sanctions_hit"] == "Yes")
    | (df["adverse_news_flag"] == "Yes")
].copy()


# -----------------------------
# Summary tables
# -----------------------------
total_clients = len(df)
low_clients = (df["risk_level"] == "Low").sum()
medium_clients = (df["risk_level"] == "Medium").sum()
high_clients = (df["risk_level"] == "High").sum()
edd_clients = (df["risk_level"] == "EDD Required").sum()

summary_metrics = pd.DataFrame(
    {
        "Metric": [
            "Total Clients",
            "Low Risk Clients",
            "Medium Risk Clients",
            "High Risk Clients",
            "EDD Required Clients",
            "PEP Flag Clients",
            "Sanctions Hit Clients",
            "Adverse News Clients",
            "Documentation Gap Clients",
            "Average Total Risk Score",
        ],
        "Value": [
            total_clients,
            low_clients,
            medium_clients,
            high_clients,
            edd_clients,
            (df["pep_flag"] == "Yes").sum(),
            (df["sanctions_hit"] == "Yes").sum(),
            (df["adverse_news_flag"] == "Yes").sum(),
            len(documentation_gaps),
            round(df["total_risk_score"].mean(), 2),
        ],
    }
)

risk_distribution = (
    df["risk_level"]
    .value_counts()
    .reindex(["Low", "Medium", "High", "EDD Required"])
    .fillna(0)
    .astype(int)
    .reset_index()
)
risk_distribution.columns = ["Risk Level", "Client Count"]
risk_distribution["Percentage"] = (
    risk_distribution["Client Count"] / total_clients
).round(4)

sector_distribution = (
    df.groupby(["sector", "risk_level"])
    .size()
    .reset_index(name="Client Count")
    .sort_values(["sector", "risk_level"])
)

jurisdiction_distribution = (
    df.groupby(["registration_jurisdiction", "risk_level"])
    .size()
    .reset_index(name="Client Count")
    .sort_values(["registration_jurisdiction", "risk_level"])
)

product_distribution = (
    df.groupby(["product_type", "risk_level"])
    .size()
    .reset_index(name="Client Count")
    .sort_values(["product_type", "risk_level"])
)

top_high_risk_jurisdictions = (
    high_risk_cases.groupby("registration_jurisdiction")
    .size()
    .reset_index(name="High or EDD Client Count")
    .sort_values("High or EDD Client Count", ascending=False)
)

top_high_risk_sectors = (
    high_risk_cases.groupby("sector")
    .size()
    .reset_index(name="High or EDD Client Count")
    .sort_values("High or EDD Client Count", ascending=False)
)


# -----------------------------
# Methodology sheet
# -----------------------------
methodology = pd.DataFrame(
    {
        "Section": [
            "Project Objective",
            "Data Source",
            "Jurisdiction Risk",
            "Sector Risk",
            "Ownership Complexity Risk",
            "Transaction Behaviour Risk",
            "Screening Risk",
            "Documentation Risk",
            "Total Risk Score",
            "Override Rule 1",
            "Override Rule 2",
            "Override Rule 3",
            "Limitations",
        ],
        "Description": [
            "Classify synthetic cross-border corporate clients into different KYC/AML risk levels.",
            "Synthetic data only. No real client, personal or confidential business data is used.",
            "20% weight. Captures registration jurisdiction, operating region and high-risk country exposure.",
            "15% weight. Captures inherent risk from industry sector.",
            "15% weight. Captures ownership layers and whether UBO has been identified.",
            "20% weight. Captures transaction amount, frequency, counterparty concentration and anomaly score.",
            "20% weight. Captures PEP, sanctions and adverse news indicators.",
            "10% weight. Captures KYC documentation completeness, source of funds verification and business purpose clarity.",
            "Weighted average of the six risk dimensions, scaled from 0 to 100.",
            "Sanctions hit leads to EDD Required regardless of total score.",
            "PEP flag combined with adverse news leads to EDD Required.",
            "Unidentified UBO or high-risk exposure with documentation gaps can trigger High or EDD Required.",
            "This is a simplified rule-based portfolio project and not a validated institutional AML model.",
        ],
    }
)


# -----------------------------
# Excel export with formatting
# -----------------------------
with pd.ExcelWriter(OUTPUT_FILE, engine="xlsxwriter") as writer:
    workbook = writer.book

    # Formats
    title_fmt = workbook.add_format(
        {"bold": True, "font_size": 16, "bg_color": "#1F4E78", "font_color": "white"}
    )
    header_fmt = workbook.add_format(
        {"bold": True, "bg_color": "#D9EAF7", "border": 1}
    )
    number_fmt = workbook.add_format({"num_format": "#,##0"})
    percent_fmt = workbook.add_format({"num_format": "0.0%"})
    score_fmt = workbook.add_format({"num_format": "0.00"})
    text_wrap_fmt = workbook.add_format({"text_wrap": True, "valign": "top"})

    # Write sheets
    summary_metrics.to_excel(writer, sheet_name="Executive Summary", index=False, startrow=2)
    risk_distribution.to_excel(writer, sheet_name="Dashboard Data", index=False, startrow=0)
    sector_distribution.to_excel(writer, sheet_name="Dashboard Data", index=False, startrow=8)
    jurisdiction_distribution.to_excel(writer, sheet_name="Dashboard Data", index=False, startrow=25)
    product_distribution.to_excel(writer, sheet_name="Dashboard Data", index=False, startrow=45)
    top_high_risk_jurisdictions.to_excel(writer, sheet_name="Dashboard Data", index=False, startrow=62)
    top_high_risk_sectors.to_excel(writer, sheet_name="Dashboard Data", index=False, startrow=78)

    df.to_excel(writer, sheet_name="Client Risk Register", index=False)
    edd_cases.to_excel(writer, sheet_name="EDD Cases", index=False)
    high_risk_cases.to_excel(writer, sheet_name="High Risk Cases", index=False)
    documentation_gaps.to_excel(writer, sheet_name="Documentation Gaps", index=False)
    screening_hits.to_excel(writer, sheet_name="Screening Hits", index=False)
    methodology.to_excel(writer, sheet_name="Methodology", index=False)

    # Executive Summary formatting
    ws = writer.sheets["Executive Summary"]
    ws.write("A1", "Executive Summary - KYC/AML Risk Scoring", title_fmt)
    ws.set_column("A:A", 35)
    ws.set_column("B:B", 20)
    ws.freeze_panes(3, 0)

    # Dashboard Data formatting
    ws = writer.sheets["Dashboard Data"]
    ws.set_column("A:A", 35)
    ws.set_column("B:D", 20)
    ws.write("A1", "Risk Level", header_fmt)
    ws.write("B1", "Client Count", header_fmt)
    ws.write("C1", "Percentage", header_fmt)
    ws.set_column("C:C", 15, percent_fmt)

    ws.write("A8", "Sector", header_fmt)
    ws.write("B8", "Risk Level", header_fmt)
    ws.write("C8", "Client Count", header_fmt)

    ws.write("A25", "Registration Jurisdiction", header_fmt)
    ws.write("B25", "Risk Level", header_fmt)
    ws.write("C25", "Client Count", header_fmt)

    ws.write("A45", "Product Type", header_fmt)
    ws.write("B45", "Risk Level", header_fmt)
    ws.write("C45", "Client Count", header_fmt)

    ws.write("A62", "High-Risk Jurisdictions", header_fmt)
    ws.write("B62", "High or EDD Client Count", header_fmt)

    ws.write("A78", "High-Risk Sectors", header_fmt)
    ws.write("B78", "High or EDD Client Count", header_fmt)

    # Client-level sheet formatting
    client_sheets = [
        "Client Risk Register",
        "EDD Cases",
        "High Risk Cases",
        "Documentation Gaps",
        "Screening Hits",
    ]

    for sheet_name in client_sheets:
        ws = writer.sheets[sheet_name]
        ws.freeze_panes(1, 0)
        ws.autofilter(0, 0, len(df), len(df.columns) - 1)
        ws.set_column("A:B", 18)
        ws.set_column("C:F", 24)
        ws.set_column("G:J", 18)
        ws.set_column("K:K", 22, number_fmt)
        ws.set_column("L:M", 18)
        ws.set_column("N:S", 18)
        ws.set_column("T:AA", 18, score_fmt)
        ws.set_column("AB:AC", 28)

        # Conditional formatting for total risk score
        if "total_risk_score" in df.columns:
            score_col_index = df.columns.get_loc("total_risk_score")
            first_row = 1
            last_row = max(len(df), 1)
            ws.conditional_format(
                first_row,
                score_col_index,
                last_row,
                score_col_index,
                {
                    "type": "3_color_scale",
                    "min_color": "#63BE7B",
                    "mid_color": "#FFEB84",
                    "max_color": "#F8696B",
                },
            )

    # Methodology formatting
    ws = writer.sheets["Methodology"]
    ws.set_column("A:A", 28)
    ws.set_column("B:B", 100, text_wrap_fmt)
    ws.freeze_panes(1, 0)


print("Risk output workbook generated successfully.")
print(f"Saved to: {OUTPUT_FILE}")
print()
print("Workbook sheets created:")
print("- Executive Summary")
print("- Client Risk Register")
print("- EDD Cases")
print("- High Risk Cases")
print("- Documentation Gaps")
print("- Screening Hits")
print("- Dashboard Data")
print("- Methodology")