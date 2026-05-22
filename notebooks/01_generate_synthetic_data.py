from pathlib import Path
import numpy as np
import pandas as pd


# -----------------------------
# Project paths
# -----------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

DATA_DIR.mkdir(exist_ok=True)
OUTPUTS_DIR.mkdir(exist_ok=True)


# -----------------------------
# Random seed for reproducibility
# -----------------------------
rng = np.random.default_rng(seed=42)
N_CLIENTS = 500


# -----------------------------
# Helper functions
# -----------------------------
def yes_no(probability_yes: float, size: int) -> np.ndarray:
    """Generate Yes/No values based on probability of Yes."""
    return np.where(rng.random(size) < probability_yes, "Yes", "No")


def clip_score(values) -> np.ndarray:
    """Clip numeric scores to 0-100."""
    return np.clip(values, 0, 100).round(2)


# -----------------------------
# Synthetic client attributes
# -----------------------------
jurisdictions = [
    "Mainland China",
    "Hong Kong",
    "Singapore",
    "United Kingdom",
    "United Arab Emirates",
    "British Virgin Islands",
    "Cayman Islands",
    "High-Risk Jurisdiction A",
    "High-Risk Jurisdiction B",
]

jurisdiction_probs = [0.22, 0.18, 0.15, 0.12, 0.10, 0.08, 0.07, 0.05, 0.03]

operating_regions = [
    "Mainland China",
    "Hong Kong",
    "Southeast Asia",
    "Europe",
    "Middle East",
    "Offshore Financial Centre",
    "High-Risk Region",
]

operating_region_probs = [0.24, 0.18, 0.18, 0.14, 0.10, 0.10, 0.06]

sectors = [
    "Manufacturing",
    "Trading",
    "Import/Export",
    "FinTech",
    "Real Estate",
    "Professional Services",
    "Crypto-related",
    "Online Gaming",
    "Charity/Non-profit",
]

sector_probs = [0.20, 0.18, 0.15, 0.12, 0.10, 0.10, 0.06, 0.04, 0.05]

product_types = [
    "Cross-border payment",
    "Trade finance",
    "FX service",
    "Corporate account",
    "Virtual account",
    "Investment product access",
]

product_probs = [0.25, 0.22, 0.18, 0.16, 0.10, 0.09]


client_id = [f"C{i:04d}" for i in range(1, N_CLIENTS + 1)]
client_name = [f"Client_{i:04d} Ltd" for i in range(1, N_CLIENTS + 1)]

registration_jurisdiction = rng.choice(jurisdictions, size=N_CLIENTS, p=jurisdiction_probs)
operating_region = rng.choice(operating_regions, size=N_CLIENTS, p=operating_region_probs)
sector = rng.choice(sectors, size=N_CLIENTS, p=sector_probs)
product_type = rng.choice(product_types, size=N_CLIENTS, p=product_probs)

years_in_operation = rng.integers(1, 31, size=N_CLIENTS)
ownership_layers = rng.choice([1, 2, 3, 4, 5], size=N_CLIENTS, p=[0.35, 0.30, 0.20, 0.10, 0.05])

# UBO identification becomes harder when ownership layers are complex
ubo_identified = np.where(
    ownership_layers >= 4,
    yes_no(0.65, N_CLIENTS),
    yes_no(0.90, N_CLIENTS),
)

# High-risk country exposure is more likely for certain jurisdictions/regions
base_high_risk_exposure = yes_no(0.12, N_CLIENTS)
high_risk_country_exposure = np.where(
    (pd.Series(registration_jurisdiction).str.contains("High-Risk").to_numpy())
    | (pd.Series(operating_region).str.contains("High-Risk").to_numpy()),
    "Yes",
    base_high_risk_exposure,
)

# Transaction variables
expected_monthly_transaction_amount = rng.lognormal(mean=12.4, sigma=1.0, size=N_CLIENTS).round(0)
expected_monthly_transaction_amount = np.clip(expected_monthly_transaction_amount, 20_000, 5_000_000)

transaction_frequency = rng.poisson(lam=28, size=N_CLIENTS)
transaction_frequency = np.clip(transaction_frequency, 1, 180)

counterparty_concentration = rng.beta(a=2, b=4, size=N_CLIENTS).round(2)
transaction_anomaly_score = rng.normal(loc=42, scale=22, size=N_CLIENTS)
transaction_anomaly_score = clip_score(transaction_anomaly_score)

# Screening indicators
pep_flag = yes_no(0.08, N_CLIENTS)
sanctions_hit = yes_no(0.025, N_CLIENTS)
adverse_news_flag = yes_no(0.14, N_CLIENTS)

# Documentation indicators
documentation_complete = yes_no(0.82, N_CLIENTS)
source_of_funds_verified = yes_no(0.78, N_CLIENTS)
business_purpose_clear = yes_no(0.84, N_CLIENTS)


# -----------------------------
# Risk scoring rules
# -----------------------------
jurisdiction_base_score = {
    "Mainland China": 35,
    "Hong Kong": 30,
    "Singapore": 20,
    "United Kingdom": 20,
    "United Arab Emirates": 45,
    "British Virgin Islands": 70,
    "Cayman Islands": 65,
    "High-Risk Jurisdiction A": 90,
    "High-Risk Jurisdiction B": 95,
}

operating_region_score = {
    "Mainland China": 35,
    "Hong Kong": 30,
    "Southeast Asia": 45,
    "Europe": 25,
    "Middle East": 55,
    "Offshore Financial Centre": 70,
    "High-Risk Region": 90,
}

sector_score_map = {
    "Manufacturing": 25,
    "Trading": 45,
    "Import/Export": 50,
    "FinTech": 55,
    "Real Estate": 60,
    "Professional Services": 35,
    "Crypto-related": 85,
    "Online Gaming": 80,
    "Charity/Non-profit": 65,
}

registration_score = pd.Series(registration_jurisdiction).map(jurisdiction_base_score).to_numpy()
operation_score = pd.Series(operating_region).map(operating_region_score).to_numpy()

jurisdiction_risk_score = clip_score(
    0.6 * registration_score
    + 0.4 * operation_score
    + np.where(high_risk_country_exposure == "Yes", 20, 0)
)

sector_risk_score = pd.Series(sector).map(sector_score_map).to_numpy().astype(float)

ownership_risk_score = clip_score(
    ownership_layers * 14
    + np.where(ubo_identified == "No", 45, 0)
)

amount_score = np.select(
    [
        expected_monthly_transaction_amount < 100_000,
        expected_monthly_transaction_amount < 500_000,
        expected_monthly_transaction_amount < 1_500_000,
        expected_monthly_transaction_amount >= 1_500_000,
    ],
    [20, 40, 65, 85],
)

frequency_score = np.select(
    [
        transaction_frequency < 10,
        transaction_frequency < 40,
        transaction_frequency < 90,
        transaction_frequency >= 90,
    ],
    [20, 40, 65, 85],
)

concentration_score = counterparty_concentration * 100

transaction_risk_score = clip_score(
    0.30 * amount_score
    + 0.25 * frequency_score
    + 0.25 * concentration_score
    + 0.20 * transaction_anomaly_score
)

screening_risk_score = clip_score(
    np.where(pep_flag == "Yes", 50, 0)
    + np.where(sanctions_hit == "Yes", 100, 0)
    + np.where(adverse_news_flag == "Yes", 60, 0)
)

documentation_risk_score = clip_score(
    np.where(documentation_complete == "No", 45, 0)
    + np.where(source_of_funds_verified == "No", 35, 0)
    + np.where(business_purpose_clear == "No", 30, 0)
)

total_risk_score = clip_score(
    jurisdiction_risk_score * 0.20
    + sector_risk_score * 0.15
    + ownership_risk_score * 0.15
    + transaction_risk_score * 0.20
    + screening_risk_score * 0.20
    + documentation_risk_score * 0.10
)


# -----------------------------
# Classification and override rules
# -----------------------------
risk_level = np.select(
    [
        total_risk_score < 40,
        total_risk_score < 65,
        total_risk_score < 85,
        total_risk_score >= 85,
    ],
    ["Low", "Medium", "High", "EDD Required"],
    default="Medium",
)

# Override 1: sanctions hit
risk_level = np.where(sanctions_hit == "Yes", "EDD Required", risk_level)

# Override 2: PEP + adverse news
risk_level = np.where(
    (pep_flag == "Yes") & (adverse_news_flag == "Yes"),
    "EDD Required",
    risk_level,
)

# Override 3: UBO not identified with already elevated risk
risk_level = np.where(
    (ubo_identified == "No") & (total_risk_score >= 60),
    "EDD Required",
    risk_level,
)

risk_level = np.where(
    (ubo_identified == "No") & (total_risk_score < 60),
    "High",
    risk_level,
)

# Override 4: high-risk country exposure + incomplete documentation
risk_level = np.where(
    (high_risk_country_exposure == "Yes") & (documentation_complete == "No"),
    "EDD Required",
    risk_level,
)

# Override 5: source of funds not verified + high anomaly score
risk_level = np.where(
    (source_of_funds_verified == "No") & (transaction_anomaly_score > 70),
    "EDD Required",
    risk_level,
)


recommended_action_map = {
    "Low": "Standard onboarding",
    "Medium": "Compliance review",
    "High": "Enhanced due diligence",
    "EDD Required": "Escalate to compliance team",
}

recommended_action = pd.Series(risk_level).map(recommended_action_map).to_numpy()


# -----------------------------
# Build final DataFrame
# -----------------------------
df = pd.DataFrame(
    {
        "client_id": client_id,
        "client_name": client_name,
        "registration_jurisdiction": registration_jurisdiction,
        "operating_region": operating_region,
        "sector": sector,
        "years_in_operation": years_in_operation,
        "ownership_layers": ownership_layers,
        "ubo_identified": ubo_identified,
        "high_risk_country_exposure": high_risk_country_exposure,
        "product_type": product_type,
        "expected_monthly_transaction_amount": expected_monthly_transaction_amount.astype(int),
        "transaction_frequency": transaction_frequency.astype(int),
        "counterparty_concentration": counterparty_concentration,
        "pep_flag": pep_flag,
        "sanctions_hit": sanctions_hit,
        "adverse_news_flag": adverse_news_flag,
        "documentation_complete": documentation_complete,
        "source_of_funds_verified": source_of_funds_verified,
        "business_purpose_clear": business_purpose_clear,
        "transaction_anomaly_score": transaction_anomaly_score,
        "jurisdiction_risk_score": jurisdiction_risk_score,
        "sector_risk_score": sector_risk_score,
        "ownership_risk_score": ownership_risk_score,
        "transaction_risk_score": transaction_risk_score,
        "screening_risk_score": screening_risk_score,
        "documentation_risk_score": documentation_risk_score,
        "total_risk_score": total_risk_score,
        "risk_level": risk_level,
        "recommended_action": recommended_action,
    }
)


# -----------------------------
# Save outputs
# -----------------------------
csv_path = DATA_DIR / "synthetic_clients.csv"
excel_path = OUTPUTS_DIR / "synthetic_clients_preview.xlsx"

df.to_csv(csv_path, index=False)
df.head(50).to_excel(excel_path, index=False)

print("Synthetic client dataset generated successfully.")
print(f"CSV saved to: {csv_path}")
print(f"Excel preview saved to: {excel_path}")
print()
print("Risk level distribution:")
print(df["risk_level"].value_counts())
print()
print("Sample rows:")
print(df.head())