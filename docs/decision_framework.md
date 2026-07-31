# Merchant Onboarding Risk Decision Framework

## 1. Objective

The framework simulates how a payment institution or fintech platform could triage synthetic merchant onboarding applications. It combines application intake, KYB/KYC documentation checks, ownership verification, MCC and business-model risk, payment exposure indicators, screening red flags, decision outcomes, review-queue routing, and management reporting.

The objective is operational decision support, not statistical prediction. The workflow is intentionally transparent and rule based so that every outcome can be traced to one or more reason codes.

## 2. Decision Flow

1. **Application intake** — capture merchant identity, legal entity, countries, business category, MCC, business model, website status, and expected payment activity.
2. **KYB/KYC completeness** — check the business licence, UBO identification, director identity, settlement bank account, source of funds, and business purpose.
3. **Screening and policy checks** — evaluate synthetic sanctions, PEP, adverse-media, restricted-business, prohibited-business, previous-processor, and jurisdiction indicators.
4. **Payment exposure assessment** — evaluate expected TPV, cross-border/CNP exposure, refund and chargeback proxies, fulfillment delay, and high-risk product indicators.
5. **Auxiliary risk score** — calculate `merchant_risk_score` and map it to `Low`, `Medium`, `High`, or `Critical`.
6. **Decision rules and overrides** — apply hard-stop and escalation rules before any score-based interpretation.
7. **Operational routing** — assign the outcome, reason codes, recommended action, review queue, and SLA priority.
8. **Management monitoring** — aggregate decisions, risk bands, reason codes, queues, documentation gaps, and priority cases in Excel.

## 3. Decision Outcomes

| Outcome | Meaning | Typical Next Step |
|---|---|---|
| **Approve** | Low-risk application with complete core evidence and no material red flags. | Proceed through standard onboarding controls. |
| **Conditional Approve** | Application can proceed with defined safeguards because the concern is limited and manageable. | Apply limits, reserve/monitoring conditions, or request a non-blocking follow-up item. |
| **Manual Review** | A specialist must resolve a material KYB, financial-crime, website, MCC, or payment-risk question before onboarding. | Hold or restrict activation pending review. |
| **Reject** | A hard-stop rule or a restricted activity combined with significant additional red flags makes the application unacceptable in this simplified workflow. | Decline, document the rationale, and retain an audit trail. |

## 4. Decision Rules

Rules are evaluated in priority order. A higher-priority outcome overrides a lower-priority one.

### Hard-stop reject rules

- `sanctions_hit = Yes` → **Reject**.
- `prohibited_business_flag = Yes` → **Reject**.
- `restricted_business_flag = Yes` plus a material additional red flag (for example adverse media, PEP, prior-processor termination, high-risk-country exposure, a core KYB gap, website mismatch, or severe payment-risk proxy) → **Reject**.

### Mandatory manual-review rules

- `restricted_business_flag = Yes` without an additional reject trigger → **Manual Review**.
- `ubo_identified = No` → **Manual Review**.
- `business_license_provided = No` → **Manual Review**.
- `website_url_status = Inactive` or `Missing` → **Manual Review**.
- `website_business_match = No` → **Manual Review**.
- High-risk MCC/product plus high expected TPV → **Manual Review**.
- Material screening or jurisdiction red flags, including PEP, adverse media, high-risk-country exposure, or prior-processor termination → **Manual Review**.
- Severe refund/chargeback proxy, or multiple elevated payment-risk indicators together → **Manual Review**.

### Conditional-approval rules

- A high refund or chargeback proxy that is elevated but not severe → **Conditional Approve** or **Manual Review**, depending on other red flags.
- A limited non-core documentation gap, such as pending bank-account/source-of-funds verification, may → **Conditional Approve** when no core KYB or screening red flag is present.
- Elevated payment exposure without a mandatory-review trigger may → **Conditional Approve** with monitoring or controls.

### Standard approval rule

- A low-risk merchant with complete documentation and no red flags → **Approve**.

## 5. Role of the Auxiliary Risk Score

`merchant_risk_score` summarises the cumulative presence of risk indicators on a `0–100` scale. It supports prioritisation, risk-band reporting, and management monitoring.

The score is **not the sole decision factor**. A low numeric score cannot override a sanctions hit or prohibited-business rule, and a high score does not automatically produce a rejection without the relevant decision rule. This separation keeps the decision logic explainable and aligned to policy-style overrides.

| Risk Band | Score Range |
|---|---:|
| Low | 0–19 |
| Medium | 20–39 |
| High | 40–64 |
| Critical | 65–100, or a sanctions/prohibited-business hard stop |

## 6. Review Queue and SLA Routing

| Queue | Typical Cases | Typical Priority |
|---|---|---|
| Auto Approval | Clean approvals | Low |
| KYB Review | UBO, licence, director/bank evidence, business-purpose, or website gaps | Normal / High |
| Financial Crime Review | PEP, adverse media, or high-risk-country exposure | High / Urgent |
| Payment Risk Review | High-risk MCC, high TPV, refund, chargeback, or fulfillment concerns | Normal / High |
| Senior Escalation | Rejections and hard-stop policy cases | Urgent |

## 7. Limitations

- Synthetic data only; no real merchant, customer, transaction, or payment data is used.
- Simplified, manually designed rule-based workflow; rules are not calibrated against a real portfolio.
- No integration with real sanctions, PEP, adverse-media, company-registry, identity, bank-account, or website-intelligence databases.
- No regulatory interpretation, production case management, audit logging, model governance, or human-review outcome feedback loop.
- Not a production risk engine and not the internal policy or workflow of Airwallex, Stripe, Adyen, Ant Group, Tencent, or any other company.
