# Merchant Onboarding & KYC/KYB Risk Decision Workflow

## 1. Project Overview

This portfolio project simulates a merchant onboarding risk decision workflow for a payment institution or fintech platform. It converts 500 reproducible synthetic merchant applications into explainable onboarding decisions, operational review queues, reason-code summaries, Excel workbooks, and English/Chinese reports.

The project is intentionally transparent and rule based. It does not claim to reproduce the internal system, policy, or data of Airwallex, Stripe, Adyen, Ant Group, Tencent, or any other company.

## 2. Business Context

Merchant onboarding requires more than a single risk score. A practical workflow must combine business and legal-entity information, KYB/KYC evidence, UBO verification, MCC and business-model risk, website checks, screening red flags, expected payment exposure, hard-stop policy rules, specialist review routing, and management monitoring.

This project demonstrates how those inputs can be structured into four clear outcomes:

- **Approve**
- **Conditional Approve**
- **Manual Review**
- **Reject**

## 3. Dataset

`data/synthetic_merchant_applications.csv` contains 500 synthetic applications generated with NumPy seed `42`. It includes:

- Merchant and application identifiers, entity type, countries, trading history, business category, MCC, and business model
- Website status and declared-business match
- Expected monthly TPV, average ticket, transaction count, cross-border/CNP exposure, refund and chargeback proxies, and fulfillment delay
- Business licence, UBO, director identity, bank account, source-of-funds, and business-purpose checks
- Synthetic sanctions, PEP, adverse-media, prior-processor, restricted/prohibited-business, and country-risk indicators

Names use the pattern `Merchant_0001 Ltd`; no real company names, website URLs, customers, merchants, transactions, or payments are used.

## 4. Merchant Onboarding Decision Workflow

1. Generate reproducible synthetic applications.
2. Validate required fields and identifiers.
3. Check KYB/KYC documentation and ownership.
4. Assess MCC, business model, website, and payment exposure.
5. Evaluate synthetic screening and policy red flags.
6. Calculate the auxiliary `merchant_risk_score` and `risk_band`.
7. Apply ordered reject, manual-review, conditional-approval, and standard-approval rules.
8. Assign reason codes, recommended actions, review queues, and SLA priorities.
9. Produce management workbooks and bilingual reports.

`merchant_risk_score` supports prioritisation and reporting; it is not the sole decision factor. Hard-stop and mandatory-review policy rules take precedence.

## 5. Decision Outcomes

| Outcome | Meaning | Typical Routing |
|---|---|---|
| Approve | Complete low-risk application with no material red flags | Auto Approval |
| Conditional Approve | Manageable document or payment-risk concern | KYB Review / Payment Risk Review |
| Manual Review | Material KYB, screening, website, MCC, or payment-risk concern | KYB / Financial Crime / Payment Risk Review |
| Reject | Hard stop or restricted activity with significant additional red flags | Senior Escalation |

## 6. Key Results

The deterministic 500-application run produces:

| Decision Outcome | Applications | Rate |
|---|---:|---:|
| Approve | 140 | 28.0% |
| Conditional Approve | 151 | 30.2% |
| Manual Review | 199 | 39.8% |
| Reject | 10 | 2.0% |

- Combined approval rate (Approve plus Conditional Approve): **58.2%**.
- Average auxiliary merchant risk score: **18.5 / 100**.
- High or urgent SLA cases: **209**.

These are synthetic demonstration results, not portfolio benchmarks or policy recommendations.

## 7. Project Outputs

| File | Description |
|---|---|
| `data/synthetic_merchant_applications.csv` | Reproducible synthetic merchant applications |
| `outputs/merchant_decision_output.xlsx` | Detailed decisions, review subsets, reason summary, policy rules, and methodology |
| `outputs/merchant_onboarding_dashboard.xlsx` | Management dashboard and operational data sheets |
| `docs/data_dictionary.md` | Field definitions and value conventions |
| `docs/decision_framework.md` | Decision flow, outcomes, rules, score role, routing, and limitations |
| `report/Project_Summary_EN.md` / `.html` | English project summary |
| `report/Project_Report_CN.md` / `.html` | Chinese project report |

## 8. Tools Used

- Python
- pandas and NumPy
- openpyxl and XlsxWriter
- matplotlib (available for optional analytical extensions)
- Markdown
- Excel
- Git

No complex machine-learning model is used.

## 9. Project Structure

```text
Cross-Border-KYC-Risk-Scoring/
├── README.md
├── requirements.txt
├── data/
│   └── synthetic_merchant_applications.csv
├── docs/
│   ├── data_dictionary.md
│   └── decision_framework.md
├── notebooks/
│   ├── 01_generate_merchant_applications.py
│   ├── 02_run_decision_engine.py
│   ├── 03_create_merchant_dashboard.py
│   └── 04_generate_report_html.py
├── outputs/
│   ├── merchant_decision_output.xlsx
│   └── merchant_onboarding_dashboard.xlsx
└── report/
    ├── Project_Summary_EN.md
    ├── Project_Summary_EN.html
    ├── Project_Report_CN.md
    └── Project_Report_CN.html
```

Legacy V1 files may remain in the repository for history, but the files above are the V2 workflow and primary project outputs.

## 10. How to Reproduce

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Run the workflow from the project root:

```bash
python3 notebooks/01_generate_merchant_applications.py
python3 notebooks/02_run_decision_engine.py
python3 notebooks/03_create_merchant_dashboard.py
python3 notebooks/04_generate_report_html.py
```

If your environment exposes Python 3 as `python`, replace `python3` with `python`.

## 11. Business Value

The project shows how policy concepts can be translated into structured data, ordered decision rules, explainable reason codes, specialist queues, SLA priorities, and management reporting. It is relevant to merchant onboarding, KYB/KYC operations, financial-crime risk, payment risk, risk analytics, and fintech product-risk roles.

## 12. Limitations

- Synthetic data only; no real merchant, customer, transaction, or payment data.
- Simplified rule-based workflow with manually designed thresholds and no real-portfolio calibration.
- No real sanctions, PEP, adverse-media, company-registry, identity, bank-account, website-intelligence, or payment-data integration.
- No production case management, audit logging, access control, regulatory mapping, quality assurance, or reviewer-feedback loop.
- Not a production risk engine.

## 13. Disclaimer

This project is for portfolio demonstration only. It does not constitute legal, regulatory, compliance, credit, underwriting, or business advice, and it does not represent the internal policy or system of any financial institution, payment company, or fintech platform.
