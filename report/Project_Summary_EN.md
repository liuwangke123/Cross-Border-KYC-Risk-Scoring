# Merchant Onboarding & KYC/KYB Risk Decision Workflow

## Project Summary

This portfolio project simulates merchant onboarding at a payment institution or fintech platform. It demonstrates how synthetic merchant applications can move from intake through KYB/KYC evidence checks, MCC and business-model assessment, screening red flags, payment-exposure review, explainable rule-based decisions, operational routing, and management reporting.

The workflow is illustrative only. It does not reproduce or claim to represent the internal systems, policies, or data of any named company.

## Synthetic Dataset

- 500 reproducible synthetic merchant applications generated with a fixed NumPy random seed.
- Synthetic names follow the pattern `Merchant_0001 Ltd`; no real company names or website URLs are used.
- The dataset covers merchant identity, entity and country fields, MCC/business model, website checks, expected TPV and transaction exposure, KYB/KYC documentation, ownership, screening flags, and policy red flags.
- Application dates in the current run range from 2025-01-01 to 2026-06-28.

## Merchant Onboarding Decision Workflow

1. **Merchant application intake** captures legal-entity, country, business category, MCC, business model, website, and expected payment information.
2. **KYB/KYC documentation checks** assess the business licence, UBO, director identity, settlement bank account, source of funds, and business purpose.
3. **MCC and business-model risk** identifies elevated, restricted, and prohibited activity.
4. **Screening red flags** cover synthetic sanctions, PEP, adverse-media, jurisdiction, and prior-processor indicators.
5. **Payment exposure indicators** assess TPV, cross-border/CNP activity, refund and chargeback proxies, and fulfillment delay.
6. **The rule-based decision engine** applies hard-stop rejects, mandatory review rules, conditional approval rules, and standard approval.
7. **Operational routing** assigns a review queue, SLA priority, recommended action, and reason-code trail.
8. **Dashboard reporting** summarises KPIs, decisions, risk bands, reasons, queues, documentation gaps, screening flags, and top-priority cases.

## Decision Outcomes and Key Results

| Decision Outcome | Applications | Rate |
|---|---:|---:|
| Approve | 140 | 28.0% |
| Conditional Approve | 151 | 30.2% |
| Manual Review | 199 | 39.8% |
| Reject | 10 | 2.0% |

- Combined approval rate (Approve plus Conditional Approve): **58.2%**.
- Average auxiliary merchant risk score: **18.5 / 100**.
- Applications with at least one documentation gap: **185**.
- Applications with at least one core synthetic screening flag: **62**.
- High or urgent SLA cases: **209**.

## Top Reason Codes

| Reason Code | Cases | Share of Applications |
|---|---:|---:|
| DOC_MISSING | 153 | 30.6% |
| CLEAN_LOW_RISK | 140 | 28.0% |
| HIGH_CHARGEBACK_PROXY | 79 | 15.8% |
| HIGH_RISK_MCC | 70 | 14.0% |
| WEBSITE_MISMATCH | 67 | 13.4% |

Reason codes are non-exclusive: one application can contribute to multiple codes. `merchant_risk_score` is an auxiliary prioritisation indicator and is not the sole decision factor; policy overrides determine hard-stop and mandatory-review outcomes.

## Project Outputs

- `data/synthetic_merchant_applications.csv`
- `outputs/merchant_decision_output.xlsx`
- `outputs/merchant_onboarding_dashboard.xlsx`
- `docs/data_dictionary.md`
- `docs/decision_framework.md`
- English and Chinese Markdown/HTML reports in `report/`

## Limitations and Disclaimer

- Synthetic data only; no real merchant, customer, transaction, or payment data.
- Simplified manually designed rule-based workflow; no machine-learning model and no real-policy calibration.
- No real sanctions, PEP, adverse-media, company-registry, identity, bank-account, website-intelligence, or payment-data integration.
- Not a production risk engine, regulatory interpretation, or representation of any company's internal workflow.
