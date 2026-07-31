# Data Dictionary

## Project Title

Merchant Onboarding & KYC/KYB Risk Decision Workflow

## Dataset Description

`data/synthetic_merchant_applications.csv` contains 500 fully synthetic merchant onboarding applications. The dataset is designed to demonstrate application intake, KYB/KYC checks, business and MCC risk, payment exposure, screening red flags, rule-based decisions, and operational review routing.

No real merchant, customer, payment, website, or financial-institution data is used. Names follow the pattern `Merchant_0001 Ltd`, and no real website URLs are generated.

## Value Conventions

- Boolean indicators use `Yes` / `No`.
- Rates are stored as decimal values (for example, `0.015` means 1.5%).
- Monetary amounts are synthetic and denominated in a generic reporting currency.
- `application_date` uses ISO format `YYYY-MM-DD`.
- Risk and decision outputs are added by `notebooks/02_run_decision_engine.py`.

## Merchant Basic Information

| Field | Type | Description | Example |
|---|---|---|---|
| `application_id` | string | Unique onboarding application identifier. | `APP0001` |
| `merchant_id` | string | Synthetic merchant identifier. | `MER0001` |
| `merchant_name` | string | Synthetic merchant name; never a real company name. | `Merchant_0001 Ltd` |
| `application_date` | date | Date the synthetic application entered the workflow. | `2026-01-15` |
| `legal_entity_type` | category | Legal form declared by the applicant. | `Private Limited Company` |
| `registration_country` | category | Synthetic country grouping for legal registration. | `United Kingdom` |
| `operating_country` | category | Main synthetic operating-country grouping. | `Singapore` |
| `years_in_business` | integer | Completed years of trading history. | `4` |
| `business_category` | category | Merchant's primary business activity. | `Software Services` |
| `mcc_code` | string | Merchant Category Code represented as a four-character identifier. | `5734` |
| `mcc_category` | category | Simplified risk-relevant MCC grouping. | `Standard` |
| `business_model` | category | Primary commercial model. | `B2B Services` |
| `website_url_status` | category | Website availability status; values are `Active`, `Inactive`, or `Missing`. | `Active` |
| `website_business_match` | category | Whether observed website content matches the declared activity. | `Yes` |

## Payment and Transaction Exposure

| Field | Type | Description | Example |
|---|---|---|---|
| `expected_monthly_tpv` | number | Expected monthly total payment volume. | `185000` |
| `average_ticket_size` | number | Expected average transaction value. | `85.50` |
| `expected_monthly_transaction_count` | integer | Expected monthly transaction count derived from the volume and ticket assumptions. | `2164` |
| `cross_border_payment_flag` | category | Whether cross-border payment activity is expected. | `Yes` |
| `card_not_present_flag` | category | Whether card-not-present activity is expected. | `Yes` |
| `refund_rate_proxy` | decimal rate | Synthetic forward-looking refund-rate proxy. | `0.032` |
| `chargeback_rate_proxy` | decimal rate | Synthetic forward-looking chargeback-rate proxy. | `0.008` |
| `fulfillment_delay_days` | integer | Expected delay between payment and fulfillment. | `7` |
| `high_risk_product_flag` | category | Whether the product or service has elevated payment-risk characteristics. | `No` |

## KYB / KYC Documentation and Ownership

| Field | Type | Description | Example |
|---|---|---|---|
| `business_license_provided` | category | Whether required business-registration evidence is provided. | `Yes` |
| `ubo_identified` | category | Whether the ultimate beneficial owner is identified. | `Yes` |
| `ubo_ownership_percentage` | decimal percentage | Ownership share of the identified UBO; `0` when no UBO is identified. | `52.40` |
| `director_id_verified` | category | Whether director identity evidence is verified. | `Yes` |
| `bank_account_verified` | category | Whether the settlement bank account is verified. | `Yes` |
| `source_of_funds_verified` | category | Whether the declared source of funds is verified. | `Yes` |
| `business_purpose_clear` | category | Whether the proposed payment activity has a clear business purpose. | `Yes` |

## Screening and Risk Red Flags

| Field | Type | Description | Example |
|---|---|---|---|
| `sanctions_hit` | category | Synthetic sanctions-screening hit indicator. No live list is queried. | `No` |
| `pep_flag` | category | Synthetic politically exposed person indicator. | `No` |
| `adverse_media_flag` | category | Synthetic adverse-media indicator. | `No` |
| `previous_processor_terminated` | category | Whether a synthetic prior processor termination is declared. | `No` |
| `restricted_business_flag` | category | Whether the activity falls within a simplified restricted-business category. | `No` |
| `prohibited_business_flag` | category | Whether the activity falls within a simplified prohibited-business category. | `No` |
| `high_risk_country_exposure` | category | Whether the application has elevated jurisdiction exposure in this demonstration. | `No` |

## Risk and Decision Outputs

| Field | Type | Description | Example |
|---|---|---|---|
| `merchant_risk_score` | integer | Auxiliary rule-based indicator from `0` to `100`; it is not the sole decision factor. | `28` |
| `risk_band` | category | Auxiliary score band: `Low`, `Medium`, `High`, or `Critical`. | `Medium` |
| `decision_status` | category | Final workflow outcome: `Approve`, `Conditional Approve`, `Manual Review`, or `Reject`. | `Manual Review` |
| `primary_reason_code` | string | Highest-priority reason code explaining the outcome. | `UBO_NOT_IDENTIFIED` |
| `all_reason_codes` | string | Semicolon-delimited list of all applicable reason codes. | `UBO_NOT_IDENTIFIED; DOC_MISSING` |
| `recommended_action` | string | Operational next step attached to the decision. | `Hold onboarding pending KYB evidence.` |
| `review_queue` | category | Operational destination: `Auto Approval`, `KYB Review`, `Financial Crime Review`, `Payment Risk Review`, or `Senior Escalation`. | `KYB Review` |
| `sla_priority` | category | Handling priority: `Low`, `Normal`, `High`, or `Urgent`. | `High` |

## Reason Code Reference

| Reason Code | Meaning |
|---|---|
| `SANCTIONS_HIT` | Synthetic sanctions screening hit. |
| `PROHIBITED_BUSINESS` | Activity classified as prohibited by the simplified policy. |
| `RESTRICTED_BUSINESS` | Activity requires restricted-business review. |
| `UBO_NOT_IDENTIFIED` | Ultimate beneficial owner not identified. |
| `DOC_MISSING` | One or more material KYB/KYC checks are incomplete. |
| `WEBSITE_MISMATCH` | Website is inactive/missing or does not match the declared business. |
| `HIGH_RISK_MCC` | Elevated MCC or product risk. |
| `HIGH_TPV_EXPOSURE` | Expected monthly TPV exceeds the demonstration threshold. |
| `HIGH_CHARGEBACK_PROXY` | Chargeback proxy is elevated. |
| `HIGH_REFUND_PROXY` | Refund proxy is elevated. |
| `ADVERSE_MEDIA` | Synthetic adverse-media indicator. |
| `PEP_FLAG` | Synthetic PEP indicator. |
| `HIGH_RISK_COUNTRY` | Elevated synthetic jurisdiction-exposure indicator. |
| `PROCESSOR_TERMINATION` | Prior processor termination is declared. |
| `FULFILLMENT_RISK` | Expected fulfillment delay exceeds the workflow threshold. |
| `CLEAN_LOW_RISK` | Complete, low-risk application with no material red flags. |
