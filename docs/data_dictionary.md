# Data Dictionary

## Project Title
Cross-Border Client Onboarding & KYC/AML Risk Scoring Dashboard

## Dataset Description
This project uses a synthetic corporate client dataset to simulate a cross-border financial client onboarding scenario.

The dataset does not contain real client information, personal data or confidential business data.

## Field List

| Field Name | Description | Example |
|---|---|---|
| client_id | Unique client identifier | C0001 |
| client_name | Synthetic company name | Client_0001 Ltd |
| registration_jurisdiction | Client registration location | Mainland China, Hong Kong, Singapore, BVI |
| operating_region | Main business operating region | Mainland China, Southeast Asia, Europe |
| sector | Client industry sector | Trading, FinTech, Real Estate, Manufacturing |
| years_in_operation | Number of years since incorporation | 3 |
| ownership_layers | Number of ownership layers | 1, 2, 3, 4 |
| ubo_identified | Whether ultimate beneficial owner is identified | Yes / No |
| high_risk_country_exposure | Whether client has exposure to high-risk jurisdictions | Yes / No |
| product_type | Financial product or service requested | Cross-border payment, Trade finance, FX service |
| expected_monthly_transaction_amount | Expected monthly transaction volume | 500000 |
| transaction_frequency | Expected transaction frequency per month | 25 |
| counterparty_concentration | Share of transactions with top counterparty | 0.65 |
| pep_flag | Whether client or related party is PEP-linked | Yes / No |
| sanctions_hit | Whether there is a sanctions screening hit | Yes / No |
| adverse_news_flag | Whether adverse media is identified | Yes / No |
| documentation_complete | Whether KYC documents are complete | Yes / No |
| source_of_funds_verified | Whether source of funds is verified | Yes / No |
| business_purpose_clear | Whether business purpose is clearly documented | Yes / No |
| transaction_anomaly_score | Simulated transaction anomaly score | 0-100 |
| jurisdiction_risk_score | Risk score for jurisdiction exposure | 0-100 |
| sector_risk_score | Risk score for industry sector | 0-100 |
| ownership_risk_score | Risk score for ownership complexity | 0-100 |
| transaction_risk_score | Risk score for transaction behaviour | 0-100 |
| screening_risk_score | Risk score for PEP/sanctions/adverse news | 0-100 |
| documentation_risk_score | Risk score for documentation quality | 0-100 |
| total_risk_score | Weighted total risk score | 0-100 |
| risk_level | Final risk classification | Low, Medium, High, EDD Required |
| recommended_action | Suggested compliance action | Approve, Review, EDD, Escalate |

## Risk Level Definition

| Risk Level | Score Range | Suggested Action |
|---|---:|---|
| Low | 0–39 | Standard onboarding |
| Medium | 40–64 | Compliance review |
| High | 65–84 | Enhanced due diligence |
| EDD Required | 85–100 or sanctions hit | Escalation to compliance team |

## Notes
- All data is simulated.
- The scoring logic is rule-based and designed for portfolio demonstration.
- The framework is simplified and does not represent any specific financial institution's internal risk model.