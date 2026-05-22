# Cross-Border Client Onboarding & KYC/AML Risk Scoring Dashboard

## 1. Project Overview

This project simulates a cross-border corporate client onboarding scenario and develops a rule-based KYC/AML risk scoring workflow.

The objective is to demonstrate how structured client information, risk indicators and documentation checks can be used to classify corporate clients into different KYC/AML risk levels and identify cases requiring enhanced due diligence.

The project is designed as a portfolio project for roles related to financial crime compliance, KYC/AML operations, cross-border financial services, risk analytics, client onboarding and fintech product risk control.

## 2. Business Context

Cross-border financial services involve multiple risk dimensions, including:

- Jurisdiction risk
- Sector risk
- Ownership complexity
- Transaction behaviour
- Sanctions exposure
- Politically exposed person indicators
- Adverse news
- KYC documentation quality

A structured KYC/AML risk scoring workflow can help compliance and risk teams identify high-risk clients, prioritise review resources and maintain a clear audit trail for onboarding decisions.

## 3. Dataset

The project uses a synthetic dataset of 500 corporate clients.

No real client information, personal data or confidential business data is used.

The dataset includes:

- Client registration jurisdiction and operating region
- Sector and requested financial product type
- Ownership complexity and UBO identification status
- Expected monthly transaction amount and frequency
- Counterparty concentration and transaction anomaly score
- PEP, sanctions and adverse news indicators
- KYC documentation completeness, source of funds verification and business purpose clarity

## 4. Risk Scoring Methodology

The scoring framework uses six risk dimensions:

| Risk Dimension | Weight |
|---|---:|
| Jurisdiction Risk | 20% |
| Sector Risk | 15% |
| Ownership Complexity Risk | 15% |
| Transaction Behaviour Risk | 20% |
| Screening Risk | 20% |
| Documentation Risk | 10% |

Clients are classified into four categories:

| Risk Level | Suggested Action |
|---|---|
| Low | Standard onboarding |
| Medium | Compliance review |
| High | Enhanced due diligence |
| EDD Required | Escalation to compliance team |

Override rules are applied for major red flags, including sanctions hits, PEP combined with adverse news, unidentified UBO, high-risk country exposure with incomplete documentation, and unverified source of funds combined with high anomaly scores.

## 5. Key Results

In the synthetic portfolio of 500 clients:

| Risk Level | Client Count | Percentage |
|---|---:|---:|
| Low | 316 | 63.2% |
| Medium | 77 | 15.4% |
| High | 56 | 11.2% |
| EDD Required | 51 | 10.2% |

Additional findings:

- 107 clients are classified as High Risk or EDD Required.
- 233 clients have at least one documentation-related gap.
- 125 clients have at least one screening-related indicator.

## 6. Project Outputs

| File | Description |
|---|---|
| `data/synthetic_clients.csv` | Synthetic corporate client dataset |
| `outputs/risk_scored_clients.xlsx` | Full client risk scoring workbook |
| `outputs/risk_dashboard.xlsx` | Excel dashboard for management-level KYC/AML risk monitoring |
| `report/Project_Summary_EN.pdf` | English project summary |
| `report/Project_Report_CN.pdf` | Chinese project report |
| `docs/data_dictionary.md` | Dataset field definitions |
| `docs/scoring_framework.md` | Risk scoring framework explanation |
| `notebooks/01_generate_synthetic_data.py` | Python script for synthetic data generation |
| `notebooks/02_create_risk_outputs.py` | Python script for risk output workbook |
| `notebooks/03_create_dashboard.py` | Python script for Excel dashboard |
| `notebooks/04_generate_report_html.py` | Python script for report HTML generation |

## 7. Tools Used

- Python
- pandas
- NumPy
- Excel
- xlsxwriter
- Markdown
- GitHub

## 8. Project Structure

```text
Cross-Border-KYC-Risk-Scoring/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   └── synthetic_clients.csv
│
├── docs/
│   ├── data_dictionary.md
│   └── scoring_framework.md
│
├── notebooks/
│   ├── 01_generate_synthetic_data.py
│   ├── 02_create_risk_outputs.py
│   ├── 03_create_dashboard.py
│   └── 04_generate_report_html.py
│
├── outputs/
│   ├── synthetic_clients_preview.xlsx
│   ├── risk_scored_clients.xlsx
│   └── risk_dashboard.xlsx
│
└── report/
    ├── Project_Summary_EN.md
    ├── Project_Summary_EN.html
    ├── Project_Summary_EN.pdf
    ├── Project_Report_CN.md
    ├── Project_Report_CN.html
    └── Project_Report_CN.pdf
```

## 9. How to Reproduce

Clone this repository and install dependencies:

```bash
pip install -r requirements.txt
```

Run the scripts in order:

```bash
python notebooks/01_generate_synthetic_data.py
python notebooks/02_create_risk_outputs.py
python notebooks/03_create_dashboard.py
python notebooks/04_generate_report_html.py
```

The generated files will be saved in the `data/`, `outputs/` and `report/` folders.

## 10. Business Value

This project demonstrates the ability to translate KYC/AML risk concepts into a structured analytical workflow.

It combines:

- Synthetic data generation
- Client risk factor design
- Rule-based risk scoring
- Override rules for major red flags
- High-risk and EDD case identification
- Documentation gap analysis
- Excel dashboard reporting
- Methodology documentation

The workflow is relevant to roles in financial crime compliance, KYC/AML operations, client onboarding, cross-border financial services, fintech product risk control and risk analytics.

## 11. Limitations

This project is a simplified portfolio demonstration and has several limitations:

- The dataset is synthetic and does not represent any real client portfolio.
- The scoring rules are manually designed and not calibrated using real institutional data.
- The framework does not connect to real sanctions, PEP or adverse news databases.
- The risk model is rule-based and does not include statistical model validation.
- The project does not represent any financial institution's internal AML policy.

## 12. Disclaimer

This project is for portfolio demonstration only. It uses synthetic data and a simplified rule-based scoring framework. It does not represent a validated institutional AML model, regulatory advice or any specific financial institution's internal policy.