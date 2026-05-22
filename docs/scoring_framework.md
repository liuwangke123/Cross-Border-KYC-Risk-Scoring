# KYC/AML Risk Scoring Framework

## Objective
The objective of this framework is to classify synthetic cross-border corporate clients into different KYC/AML risk levels based on structured risk factors.

## Risk Dimensions and Weights

| Risk Dimension | Weight | Description |
|---|---:|---|
| Jurisdiction Risk | 20% | Risk from registration location, operating region and high-risk country exposure |
| Sector Risk | 15% | Risk from the client's industry sector |
| Ownership Complexity Risk | 15% | Risk from complex ownership layers and unidentified UBO |
| Transaction Behaviour Risk | 20% | Risk from transaction amount, frequency, counterparty concentration and anomaly score |
| Screening Risk | 20% | Risk from PEP, sanctions and adverse news indicators |
| Documentation Risk | 10% | Risk from incomplete KYC documents, unclear business purpose and unverified source of funds |

## Total Risk Score Formula

Total Risk Score =
Jurisdiction Risk Score × 20%
+ Sector Risk Score × 15%
+ Ownership Risk Score × 15%
+ Transaction Risk Score × 20%
+ Screening Risk Score × 20%
+ Documentation Risk Score × 10%

## Risk Classification

| Total Score | Risk Level | Recommended Action |
|---:|---|---|
| 0–39 | Low | Standard onboarding |
| 40–64 | Medium | Compliance review |
| 65–84 | High | Enhanced due diligence |
| 85–100 | EDD Required | Escalation to compliance team |

## Override Rules

Certain red flags should override the normal score-based classification.

| Condition | Override Result |
|---|---|
| Sanctions hit = Yes | EDD Required / Escalate |
| PEP flag = Yes and adverse news = Yes | EDD Required |
| High-risk country exposure = Yes and documentation incomplete | High or EDD Required |
| UBO not identified | High or EDD Required |
| Source of funds not verified and transaction anomaly score > 70 | EDD Required |

## Limitations
This scoring framework is simplified for portfolio demonstration. In a real financial institution, risk scoring would require validated internal data, regulatory calibration, independent model review, governance approval and ongoing monitoring.