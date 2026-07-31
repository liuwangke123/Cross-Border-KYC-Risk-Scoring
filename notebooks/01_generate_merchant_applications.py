"""Generate a reproducible synthetic merchant onboarding application dataset."""

from pathlib import Path

import numpy as np
import pandas as pd


SEED = 42
N_APPLICATIONS = 500
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_FILE = DATA_DIR / "synthetic_merchant_applications.csv"


def yes_no(rng: np.random.Generator, probability_yes: float, size: int) -> np.ndarray:
    """Return a reproducible Yes/No vector."""
    return np.where(rng.random(size) < probability_yes, "Yes", "No")


def generate_applications() -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    n = N_APPLICATIONS

    merchant_profiles = [
        ("General Retail", "5311", "Standard", "B2C E-commerce", 0.18),
        ("Professional Services", "7392", "Standard", "B2B Services", 0.16),
        ("Software Services", "5734", "Standard", "B2B Services", 0.15),
        ("Education Services", "8299", "Standard", "B2C E-commerce", 0.10),
        ("Food and Beverage", "5812", "Standard", "Brick-and-Mortar", 0.10),
        ("Wholesale Distribution", "5099", "Standard", "B2B Services", 0.09),
        ("Health and Wellness", "8099", "Standard", "B2C E-commerce", 0.08),
        ("Travel Services", "4722", "Higher Risk", "Travel Booking", 0.05),
        ("Digital Goods", "5818", "Higher Risk", "Digital Delivery", 0.04),
        ("Subscription Services", "5968", "Higher Risk", "Subscription", 0.025),
        ("Online Marketplace", "5399", "Higher Risk", "Marketplace", 0.02),
        ("Regulated Gaming", "7995", "Restricted", "Digital Delivery", 0.01),
        ("Virtual Asset Services", "6051", "Restricted", "Marketplace", 0.004),
        ("Prohibited Goods", "5999", "Prohibited", "B2C E-commerce", 0.001),
    ]
    probabilities = np.array([item[4] for item in merchant_profiles], dtype=float)
    probabilities = probabilities / probabilities.sum()
    profile_indices = rng.choice(len(merchant_profiles), size=n, p=probabilities)
    profiles = [merchant_profiles[i] for i in profile_indices]

    business_category = np.array([p[0] for p in profiles])
    mcc_code = np.array([p[1] for p in profiles])
    mcc_category = np.array([p[2] for p in profiles])
    business_model = np.array([p[3] for p in profiles])

    legal_entity_type = rng.choice(
        [
            "Private Limited Company",
            "Limited Liability Company",
            "Partnership",
            "Sole Proprietorship",
            "Public Limited Company",
        ],
        size=n,
        p=[0.50, 0.25, 0.10, 0.12, 0.03],
    )
    countries = [
        "United Kingdom",
        "Singapore",
        "Australia",
        "Canada",
        "Germany",
        "France",
        "Netherlands",
        "Japan",
        "New Zealand",
        "United Arab Emirates",
        "Brazil",
        "Mexico",
    ]
    country_probabilities = [0.18, 0.14, 0.10, 0.09, 0.09, 0.08, 0.07, 0.06, 0.04, 0.06, 0.05, 0.04]
    registration_country = rng.choice(countries, size=n, p=country_probabilities)
    operating_country = np.where(
        rng.random(n) < 0.68,
        registration_country,
        rng.choice(countries, size=n, p=country_probabilities),
    )

    application_start = np.datetime64("2025-01-01")
    application_days = rng.integers(0, 546, size=n)
    application_date = application_start + application_days.astype("timedelta64[D]")
    years_in_business = np.clip(rng.negative_binomial(3, 0.38, size=n), 0, 30)

    website_url_status = rng.choice(
        ["Active", "Inactive", "Missing"], size=n, p=[0.91, 0.05, 0.04]
    )
    website_business_match = yes_no(rng, 0.94, n)
    website_business_match[website_url_status != "Active"] = "No"

    risk_profile = np.isin(mcc_category, ["Higher Risk", "Restricted", "Prohibited"])
    expected_monthly_tpv = rng.lognormal(mean=np.log(135_000), sigma=0.95, size=n)
    expected_monthly_tpv *= np.where(risk_profile, 1.35, 1.0)
    expected_monthly_tpv = np.clip(np.round(expected_monthly_tpv / 100) * 100, 5_000, 5_000_000).astype(int)

    ticket_baseline = np.select(
        [
            business_model == "B2B Services",
            business_model == "Travel Booking",
            business_model == "Brick-and-Mortar",
            business_model == "Digital Delivery",
        ],
        [420.0, 280.0, 42.0, 28.0],
        default=75.0,
    )
    average_ticket_size = np.clip(
        ticket_baseline * rng.lognormal(mean=0.0, sigma=0.45, size=n), 5.0, 5_000.0
    ).round(2)
    transaction_noise = rng.uniform(0.88, 1.12, size=n)
    expected_monthly_transaction_count = np.maximum(
        1, np.round(expected_monthly_tpv / average_ticket_size * transaction_noise)
    ).astype(int)

    cross_border_probability = np.where(
        np.isin(business_model, ["B2B Services", "Travel Booking", "Marketplace"]), 0.52, 0.30
    )
    cross_border_payment_flag = np.where(
        rng.random(n) < cross_border_probability, "Yes", "No"
    )
    cnp_probability = np.where(
        business_model == "Brick-and-Mortar", 0.18, 0.86
    )
    card_not_present_flag = np.where(rng.random(n) < cnp_probability, "Yes", "No")

    refund_rate_proxy = rng.beta(1.5, 55, size=n)
    refund_rate_proxy += np.where(
        np.isin(business_model, ["Travel Booking", "Subscription", "Marketplace"]),
        rng.uniform(0.012, 0.045, size=n),
        0.0,
    )
    refund_rate_proxy = np.clip(refund_rate_proxy, 0, 0.22).round(4)

    chargeback_rate_proxy = rng.beta(1.2, 180, size=n)
    chargeback_rate_proxy += np.where(
        np.isin(mcc_category, ["Higher Risk", "Restricted", "Prohibited"]),
        rng.uniform(0.003, 0.016, size=n),
        0.0,
    )
    chargeback_rate_proxy = np.clip(chargeback_rate_proxy, 0, 0.10).round(4)

    fulfillment_delay_days = np.select(
        [
            business_model == "Digital Delivery",
            business_model == "Brick-and-Mortar",
            business_model == "Travel Booking",
            business_model == "Subscription",
        ],
        [rng.integers(0, 3, size=n), rng.integers(0, 5, size=n), rng.integers(7, 91, size=n), rng.integers(0, 31, size=n)],
        default=rng.integers(1, 22, size=n),
    ).astype(int)
    high_risk_product_flag = np.where(risk_profile, "Yes", yes_no(rng, 0.025, n))

    business_license_provided = yes_no(rng, 0.95, n)
    ubo_identified = yes_no(rng, 0.92, n)
    ubo_ownership_percentage = np.where(
        ubo_identified == "Yes", rng.uniform(25.01, 100.0, size=n), 0.0
    ).round(2)
    director_id_verified = yes_no(rng, 0.94, n)
    bank_account_verified = yes_no(rng, 0.91, n)
    source_of_funds_verified = yes_no(rng, 0.88, n)
    business_purpose_clear = yes_no(rng, 0.94, n)

    sanctions_hit = yes_no(rng, 0.006, n)
    pep_flag = yes_no(rng, 0.025, n)
    adverse_media_flag = yes_no(rng, 0.04, n)
    previous_processor_terminated = yes_no(rng, 0.03, n)
    restricted_business_flag = np.where(mcc_category == "Restricted", "Yes", "No")
    prohibited_business_flag = np.where(mcc_category == "Prohibited", "Yes", "No")
    high_risk_country_exposure = yes_no(rng, 0.08, n)

    # Add a small number of independent policy flags while keeping them uncommon.
    restricted_business_flag = np.where(
        (restricted_business_flag == "Yes") | (rng.random(n) < 0.008), "Yes", "No"
    )
    prohibited_business_flag = np.where(
        (prohibited_business_flag == "Yes") | (rng.random(n) < 0.004), "Yes", "No"
    )

    application_numbers = np.arange(1, n + 1)
    data = pd.DataFrame(
        {
            "application_id": [f"APP{i:04d}" for i in application_numbers],
            "merchant_id": [f"MER{i:04d}" for i in application_numbers],
            "merchant_name": [f"Merchant_{i:04d} Ltd" for i in application_numbers],
            "application_date": pd.to_datetime(application_date).strftime("%Y-%m-%d"),
            "legal_entity_type": legal_entity_type,
            "registration_country": registration_country,
            "operating_country": operating_country,
            "years_in_business": years_in_business,
            "business_category": business_category,
            "mcc_code": mcc_code,
            "mcc_category": mcc_category,
            "business_model": business_model,
            "website_url_status": website_url_status,
            "website_business_match": website_business_match,
            "expected_monthly_tpv": expected_monthly_tpv,
            "average_ticket_size": average_ticket_size,
            "expected_monthly_transaction_count": expected_monthly_transaction_count,
            "cross_border_payment_flag": cross_border_payment_flag,
            "card_not_present_flag": card_not_present_flag,
            "refund_rate_proxy": refund_rate_proxy,
            "chargeback_rate_proxy": chargeback_rate_proxy,
            "fulfillment_delay_days": fulfillment_delay_days,
            "high_risk_product_flag": high_risk_product_flag,
            "business_license_provided": business_license_provided,
            "ubo_identified": ubo_identified,
            "ubo_ownership_percentage": ubo_ownership_percentage,
            "director_id_verified": director_id_verified,
            "bank_account_verified": bank_account_verified,
            "source_of_funds_verified": source_of_funds_verified,
            "business_purpose_clear": business_purpose_clear,
            "sanctions_hit": sanctions_hit,
            "pep_flag": pep_flag,
            "adverse_media_flag": adverse_media_flag,
            "previous_processor_terminated": previous_processor_terminated,
            "restricted_business_flag": restricted_business_flag,
            "prohibited_business_flag": prohibited_business_flag,
            "high_risk_country_exposure": high_risk_country_exposure,
        }
    )
    return data


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    applications = generate_applications()
    applications.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

    print("Synthetic merchant applications generated successfully.")
    print(f"Seed: {SEED}")
    print(f"Rows: {len(applications):,}")
    print(f"Columns: {len(applications.columns)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
