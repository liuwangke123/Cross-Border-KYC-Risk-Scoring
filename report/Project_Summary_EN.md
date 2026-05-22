# Cross-Border Client Onboarding & KYC/AML Risk Scoring Dashboard

## Project Overview

This project simulates a cross-border corporate client onboarding scenario and develops a rule-based KYC/AML risk scoring workflow.

The objective is to demonstrate how structured client information, risk indicators and documentation checks can be used to classify corporate clients into different KYC/AML risk levels and identify cases requiring enhanced due diligence.

## Business Context

Cross-border financial services involve multiple risk dimensions, including jurisdiction risk, sector risk, ownership complexity, transaction behaviour, sanctions exposure, politically exposed person indicators, adverse news and documentation quality.

A structured risk scoring workflow can help compliance and risk teams prioritise review resources, identify high-risk clients and maintain a clear audit trail for onboarding decisions.

## Dataset

The project uses a synthetic dataset of 500 corporate clients. No real client data, personal data or confidential business information is used.

The dataset includes:

- Client registration jurisdiction and operating region
- Industry sector and requested product type
- Ownership complexity and UBO identification status
- Expected transaction amount and frequency
- Counterparty concentration and transaction anomaly score
- PEP, sanctions and adverse news indicators
- KYC documentation completeness, source of funds verification and business purpose clarity

## Methodology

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

## Key Outputs

The project produces:

- A synthetic client dataset
- A full client risk register
- A high-risk and EDD escalation list
- A documentation gap analysis
- A screening hit summary
- An Excel dashboard for management-level reporting
- A methodology note explaining the scoring framework

## Key Findings

In the synthetic portfolio of 500 clients:

- 316 clients are classified as Low Risk
- 77 clients are classified as Medium Risk
- 56 clients are classified as High Risk
- 51 clients require Enhanced Due Diligence or escalation
- 233 clients have at least one documentation-related gap
- 125 clients have at least one screening-related indicator

The dashboard highlights risk concentration by sector, jurisdiction, documentation quality and screening indicators.

## Tools Used

- Python
- pandas
- NumPy
- Excel
- xlsxwriter
- GitHub

## Business Value

This project demonstrates the ability to translate KYC/AML concepts into a structured analytical workflow. It combines data preparation, rule-based risk scoring, exception identification, dashboard reporting and compliance-style documentation.

The workflow is relevant to roles in financial crime compliance, client onboarding, KYC/AML operations, cross-border financial services, risk analytics and fintech product risk control.

## Disclaimer

This project is for portfolio demonstration only. It uses synthetic data and a simplified rule-based scoring framework. It does not represent a validated institutional AML model or any specific financial institution's internal policy.