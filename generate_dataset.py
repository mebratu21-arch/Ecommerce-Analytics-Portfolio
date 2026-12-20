"""
GlobalShop Online — Synthetic E-Commerce Dataset Generator
========================================================
DISCLAIMER: 100% SYNTHETIC DATA. Generated programmatically for portfolio,
educational, BI, SQL, Python, Excel 365, and LLM analytics demonstrations.
Does NOT represent real customers, companies, transactions, or personal data.
All email addresses use RFC 2606 reserved domains (@example.com / .org / .net).

Author: Senior Data Engineer & E-Commerce Data Analyst
Date Range: 2024-01-01 to 2025-12-31 (2 full calendar years)
Reproducibility: Fixed random seed (42)
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

SEED = 42
BASE_DIR = Path(__file__).resolve().parent
RAW_CSV_DIR = BASE_DIR / "data" / "csv_raw"
CLEAN_CSV_DIR = BASE_DIR / "data" / "csv_cleaned"
EXCEL_DIR = BASE_DIR / "data" / "excel"
SQL_DIR = BASE_DIR / "sql"

START_DATE = pd.Timestamp("2024-01-01")
END_DATE = pd.Timestamp("2025-12-31")


def ensure_dirs() -> None:
    for d in (RAW_CSV_DIR, CLEAN_CSV_DIR, EXCEL_DIR, SQL_DIR):
        d.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. COUNTRIES (25 markets)
# ---------------------------------------------------------------------------
def build_countries() -> Tuple[pd.DataFrame, Dict[str, List[str]]]:
    rows = [
        # code, name, region, sub_region, currency, vat_rate, zone, base_ship, avg_days, warehouse, tier, free_thresh, eu
        ("US", "United States", "North America", "Northern America", "USD", 0.080, "Zone 1", 5.99, 3, "WH-NA", "Tier 1", 75.00, "No"),
        ("CA", "Canada", "North America", "Northern America", "CAD", 0.130, "Zone 2", 8.99, 5, "WH-NA", "Tier 1", 100.00, "No"),
        ("MX", "Mexico", "Latin America", "Central America", "MXN", 0.160, "Zone 3", 12.99, 7, "WH-NA", "Tier 2", 125.00, "No"),
        ("BR", "Brazil", "Latin America", "South America", "BRL", 0.170, "Zone 4", 18.99, 10, "WH-NA", "Tier 2", 150.00, "No"),
        ("GB", "United Kingdom", "Europe", "Northern Europe", "GBP", 0.200, "Zone 1", 6.49, 3, "WH-EU", "Tier 1", 80.00, "No"),
        ("DE", "Germany", "Europe", "Western Europe", "EUR", 0.190, "Zone 1", 5.99, 3, "WH-EU", "Tier 1", 75.00, "Yes"),
        ("FR", "France", "Europe", "Western Europe", "EUR", 0.200, "Zone 1", 6.49, 4, "WH-EU", "Tier 1", 80.00, "Yes"),
        ("NL", "Netherlands", "Europe", "Western Europe", "EUR", 0.210, "Zone 1", 4.99, 2, "WH-EU", "Tier 1", 70.00, "Yes"),
        ("ES", "Spain", "Europe", "Southern Europe", "EUR", 0.210, "Zone 2", 7.99, 4, "WH-EU", "Tier 1", 90.00, "Yes"),
        ("IT", "Italy", "Europe", "Southern Europe", "EUR", 0.220, "Zone 2", 7.99, 4, "WH-EU", "Tier 1", 90.00, "Yes"),
        ("SE", "Sweden", "Europe", "Northern Europe", "SEK", 0.250, "Zone 2", 8.99, 5, "WH-EU", "Tier 2", 100.00, "Yes"),
        ("CH", "Switzerland", "Europe", "Western Europe", "CHF", 0.081, "Zone 2", 9.99, 4, "WH-EU", "Tier 1", 110.00, "No"),
        ("PL", "Poland", "Europe", "Eastern Europe", "PLN", 0.230, "Zone 2", 7.49, 4, "WH-EU", "Tier 2", 85.00, "Yes"),
        ("BE", "Belgium", "Europe", "Western Europe", "EUR", 0.210, "Zone 1", 5.49, 3, "WH-EU", "Tier 2", 75.00, "Yes"),
        ("AT", "Austria", "Europe", "Western Europe", "EUR", 0.200, "Zone 1", 6.49, 3, "WH-EU", "Tier 2", 80.00, "Yes"),
        ("NO", "Norway", "Europe", "Northern Europe", "NOK", 0.250, "Zone 3", 11.99, 5, "WH-EU", "Tier 2", 120.00, "No"),
        ("DK", "Denmark", "Europe", "Northern Europe", "DKK", 0.250, "Zone 2", 8.49, 4, "WH-EU", "Tier 2", 95.00, "Yes"),
        ("IE", "Ireland", "Europe", "Northern Europe", "EUR", 0.230, "Zone 2", 7.49, 4, "WH-EU", "Tier 2", 90.00, "Yes"),
        ("AU", "Australia", "Asia-Pacific", "Oceania", "AUD", 0.100, "Zone 3", 13.99, 6, "WH-APAC", "Tier 1", 110.00, "No"),
        ("NZ", "New Zealand", "Asia-Pacific", "Oceania", "NZD", 0.150, "Zone 4", 15.99, 8, "WH-APAC", "Tier 3", 130.00, "No"),
        ("JP", "Japan", "Asia-Pacific", "Eastern Asia", "JPY", 0.100, "Zone 2", 9.49, 5, "WH-APAC", "Tier 1", 100.00, "No"),
        ("KR", "South Korea", "Asia-Pacific", "Eastern Asia", "KRW", 0.100, "Zone 2", 9.49, 5, "WH-APAC", "Tier 2", 100.00, "No"),
        ("SG", "Singapore", "Asia-Pacific", "South-Eastern Asia", "SGD", 0.090, "Zone 1", 4.99, 2, "WH-APAC", "Tier 1", 65.00, "No"),
        ("IN", "India", "Asia-Pacific", "Southern Asia", "INR", 0.180, "Zone 3", 11.49, 7, "WH-APAC", "Tier 2", 95.00, "No"),
        ("AE", "United Arab Emirates", "Middle East", "Western Asia", "AED", 0.050, "Zone 3", 13.49, 6, "WH-EU", "Tier 2", 120.00, "No"),
    ]
    cols = [
        "country_code", "country_name", "region", "sub_region", "currency_code",
        "vat_tax_rate", "shipping_zone", "base_shipping_fee_usd", "avg_delivery_days",
        "primary_warehouse", "market_tier", "free_shipping_threshold_usd", "is_eu_member",
    ]
    df = pd.DataFrame(rows, columns=cols)

    cities = {
        "US": ["New York", "Los Angeles", "Chicago", "Houston", "Seattle", "Austin", "Boston", "Miami", "Denver", "Atlanta"],
        "CA": ["Toronto", "Vancouver", "Montreal", "Calgary", "Ottawa", "Edmonton"],
        "MX": ["Mexico City", "Guadalajara", "Monterrey", "Puebla", "Tijuana"],
        "BR": ["Sao Paulo", "Rio de Janeiro", "Brasilia", "Curitiba", "Belo Horizonte"],
        "GB": ["London", "Manchester", "Birmingham", "Edinburgh", "Bristol", "Leeds"],
        "DE": ["Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne", "Stuttgart"],
        "FR": ["Paris", "Lyon", "Marseille", "Toulouse", "Bordeaux", "Nice"],
        "NL": ["Amsterdam", "Rotterdam", "Utrecht", "Eindhoven", "The Hague"],
        "ES": ["Madrid", "Barcelona", "Valencia", "Seville", "Bilbao"],
        "IT": ["Milan", "Rome", "Turin", "Florence", "Bologna"],
        "SE": ["Stockholm", "Gothenburg", "Malmo", "Uppsala"],
        "CH": ["Zurich", "Geneva", "Basel", "Bern", "Lausanne"],
        "PL": ["Warsaw", "Krakow", "Wroclaw", "Gdansk", "Poznan"],
        "BE": ["Brussels", "Antwerp", "Ghent", "Leuven"],
        "AT": ["Vienna", "Graz", "Linz", "Salzburg"],
        "NO": ["Oslo", "Bergen", "Trondheim", "Stavanger"],
        "DK": ["Copenhagen", "Aarhus", "Odense", "Aalborg"],
        "IE": ["Dublin", "Cork", "Galway", "Limerick"],
        "AU": ["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide"],
        "NZ": ["Auckland", "Wellington", "Christchurch", "Hamilton"],
        "JP": ["Tokyo", "Osaka", "Yokohama", "Nagoya", "Fukuoka"],
        "KR": ["Seoul", "Busan", "Incheon", "Daegu"],
        "SG": ["Singapore", "Jurong East", "Tampines", "Woodlands"],
        "IN": ["Mumbai", "Bengaluru", "Delhi", "Hyderabad", "Pune", "Chennai"],
        "AE": ["Dubai", "Abu Dhabi", "Sharjah"],
    }
    return df, cities


COUNTRY_WEIGHTS = {
    "US": 0.240, "GB": 0.095, "DE": 0.085, "CA": 0.065, "FR": 0.060,
    "AU": 0.055, "NL": 0.045, "JP": 0.045, "ES": 0.032, "IT": 0.032,
    "IN": 0.030, "KR": 0.025, "SG": 0.024, "SE": 0.022, "CH": 0.020,
    "BR": 0.020, "MX": 0.018, "PL": 0.016, "BE": 0.015, "AT": 0.013,
    "AE": 0.012, "DK": 0.010, "NO": 0.009, "IE": 0.007, "NZ": 0.005,
}

PHONE_PREFIXES = {
    "US": "+1", "CA": "+1", "MX": "+52", "BR": "+55", "GB": "+44",
    "DE": "+49", "FR": "+33", "NL": "+31", "ES": "+34", "IT": "+39",
    "SE": "+46", "CH": "+41", "PL": "+48", "BE": "+32", "AT": "+43",
    "NO": "+47", "DK": "+45", "IE": "+353", "AU": "+61", "NZ": "+64",
    "JP": "+81", "KR": "+82", "SG": "+65", "IN": "+91", "AE": "+971",
}


def make_postal(cc: str, rng: np.random.Generator) -> str:
    if cc == "US":
        return f"{rng.integers(10001, 99950):05d}"
    if cc in ("DE", "FR", "ES", "IT", "KR", "MX"):
        return f"{rng.integers(10000, 99999):05d}"
    if cc == "IN":
        return f"{rng.integers(110001, 899999):06d}"
    if cc == "SG":
        return f"{rng.integers(100000, 829999):06d}"
    if cc == "JP":
        return f"{rng.integers(100, 999):03d}-{rng.integers(1000, 9999):04d}"
    if cc == "BR":
        return f"{rng.integers(10000, 99999):05d}-{rng.integers(100, 999):03d}"
    if cc == "GB":
        letters = "ABCDEFGHJKLMNPRSTUVWXY"
        return f"{rng.choice(list(letters))}{rng.choice(list(letters))}{rng.integers(1, 29)} {rng.integers(1, 9)}{rng.choice(list(letters))}{rng.choice(list(letters))}"
    if cc == "CA":
        letters = "ABCEGHJKLMNPRSTVWXY"
        return f"{rng.choice(list(letters))}{rng.integers(0, 9)}{rng.choice(list(letters))} {rng.integers(0, 9)}{rng.choice(list(letters))}{rng.integers(0, 9)}"
    if cc == "NL":
        letters = "ABCDEFGHJKLMNPRSTUVWXZ"
        return f"{rng.integers(1000, 9999)} {rng.choice(list(letters))}{rng.choice(list(letters))}"
    if cc == "PL":
        return f"{rng.integers(10, 99):02d}-{rng.integers(100, 999):03d}"
    if cc == "SE":
        return f"{rng.integers(100, 999)} {rng.integers(10, 99)}"
    if cc == "AE":
        return f"PO-{rng.integers(10000, 99999)}"
    return f"{rng.integers(1000, 9999):04d}"


# ---------------------------------------------------------------------------
# 2. CUSTOMERS (5,000 records)
# ---------------------------------------------------------------------------
FIRST_NAMES = [
    "Olivia", "Liam", "Emma", "Noah", "Sophia", "Oliver", "Amelia", "Elijah",
    "Mia", "Lucas", "Charlotte", "Mason", "Harper", "Ethan", "Evelyn", "Logan",
    "Abigail", "James", "Emily", "Benjamin", "Avery", "Henry", "Ella", "Alexander",
    "Aria", "Sebastian", "Chloe", "Daniel", "Grace", "Mateo", "Hannah", "Julian",
    "Layla", "Jack", "Nora", "Leo", "Zoe", "Owen", "Lily", "Samuel",
    "Maya", "David", "Isabella", "Gabriel", "Elena", "Carter", "Clara", "Wyatt",
    "Sienna", "Max", "Freya", "Hugo", "Lina", "Jonas", "Ananya", "Rohan",
    "Yuki", "Kenji", "Min-Jun", "Ji-Woo", "Camila", "Diego", "Fatima", "Omar",
    "Ingrid", "Soren", "Marie", "Julien", "Sofia", "Marco", "Klara", "Tomas",
    "Rachel", "Nathan", "Victoria", "Andrew", "Aisha", "Tariq", "Mei", "Wei",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas",
    "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson", "White",
    "Harris", "Clark", "Lewis", "Robinson", "Walker", "Young", "Allen", "King",
    "Wright", "Scott", "Torres", "Hill", "Flores", "Green", "Adams", "Nelson",
    "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts",
    "Mueller", "Schmidt", "Schneider", "Fischer", "Weber", "Dubois", "Laurent",
    "Moreau", "De Vries", "Bakker", "Rossi", "Conti", "Lindqvist", "Andersson",
    "Patel", "Sharma", "Nair", "Sato", "Tanaka", "Takahashi", "Kim", "Park",
    "Silva", "Santos", "Costa", "Nowak", "Kowalski", "Al-Mansoor", "Hassan",
    "Chen", "Wang", "Zhang", "Murphy", "O'Connor", "Hansen", "Nielsen",
]

DOMAINS = ["example.com", "example.org", "example.net"]


def build_customers(rng: np.random.Generator, countries_df: pd.DataFrame, cities: Dict[str, List[str]], n: int = 5000) -> pd.DataFrame:
    cc_list = list(COUNTRY_WEIGHTS.keys())
    cc_probs = np.array([COUNTRY_WEIGHTS[c] for c in cc_list])
    cc_probs /= cc_probs.sum()

    cust_cc = rng.choice(cc_list, size=n, p=cc_probs)
    firsts = rng.choice(FIRST_NAMES, size=n)
    lasts = rng.choice(LAST_NAMES, size=n)
    genders = rng.choice(["Female", "Male", "Non-Binary", "Prefer not to say"], size=n, p=[0.48, 0.46, 0.03, 0.03])

    # Age distribution skewed toward 25-44 e-commerce core
    ages = np.clip(rng.normal(loc=36, scale=11.5, size=n).round().astype(int), 18, 76)
    ref_year = 2025
    dobs = []
    age_groups = []
    for a in ages:
        by = ref_year - int(a)
        bm = int(rng.integers(1, 13))
        bd = int(rng.integers(1, 29))
        dobs.append(f"{by:04d}-{bm:02d}-{bd:02d}")
        if a <= 24:
            age_groups.append("18-24")
        elif a <= 34:
            age_groups.append("25-34")
        elif a <= 44:
            age_groups.append("35-44")
        elif a <= 54:
            age_groups.append("45-54")
        elif a <= 64:
            age_groups.append("55-64")
        else:
            age_groups.append("65+")

    # Signup dates between 2022-01-01 and 2025-12-10
    signup_start = pd.Timestamp("2022-01-01")
    signup_span = (pd.Timestamp("2025-12-10") - signup_start).days
    # Slightly more signups in 2024-2025 (growth)
    u = rng.beta(1.6, 1.0, size=n)
    signup_offsets = (u * signup_span).astype(int)
    signup_dates = [(signup_start + timedelta(days=int(d))).strftime("%Y-%m-%d") for d in signup_offsets]

    acq_channels = rng.choice(
        ["Organic Search", "Paid Search", "Social Media", "Email", "Referral", "Direct", "Affiliate"],
        size=n,
        p=[0.24, 0.22, 0.20, 0.10, 0.08, 0.11, 0.05],
    )
    opt_in = rng.choice(["Yes", "No"], size=n, p=[0.64, 0.36])

    records = []
    used_emails = set()
    for i in range(n):
        cid = f"CUST-{i + 1:05d}"
        fn, ln = firsts[i], lasts[i]
        slug_fn = fn.lower().replace(" ", "").replace("-", "").replace("'", "")
        slug_ln = ln.lower().replace(" ", "").replace("-", "").replace("'", "")
        domain = DOMAINS[int(rng.integers(0, len(DOMAINS)))]
        email = f"{slug_fn}.{slug_ln}{i + 1}@{domain}"
        while email in used_emails:
            email = f"{slug_fn}.{slug_ln}{i + 1}{rng.integers(10, 99)}@{domain}"
        used_emails.add(email)

        cc = cust_cc[i]
        city = str(rng.choice(cities[cc]))
        postal = make_postal(cc, rng)
        # Clearly synthetic 555-style middle block
        phone = f"{PHONE_PREFIXES[cc]}-555-{rng.integers(100, 999):03d}-{rng.integers(1000, 9999):04d}"

        records.append({
            "customer_id": cid,
            "first_name": fn,
            "last_name": ln,
            "full_name": f"{fn} {ln}",
            "email": email,
            "phone": phone,
            "gender": genders[i],
            "date_of_birth": dobs[i],
            "age_group": age_groups[i],
            "country_code": cc,
            "city": city,
            "postal_code": postal,
            "signup_date": signup_dates[i],
            "acquisition_channel": acq_channels[i],
            "customer_segment": "New",  # updated dynamically from actual order behavior
            "loyalty_tier": "Bronze",   # updated dynamically from actual spend
            "marketing_opt_in": opt_in[i],
            "is_active": "Yes",         # updated dynamically
        })
    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# 3. PRODUCTS (500 records across 8 realistic categories)
# ---------------------------------------------------------------------------
CATEGORY_SPECS = {
    "Electronics": {
        "code": "ELC", "count": 85, "price_range": (24.0, 799.0), "margin_range": (0.32, 0.48),
        "weight_range": (0.15, 4.5), "return_prob": 0.065,
        "subs": {
            "Audio": ["VoltCore", "SoundPulse", "AcousticPro"],
            "Wearables": ["AuraFit", "ChronoByte", "PulseEdge"],
            "Accessories": ["LumaTech", "VoltCore", "ChargeHub"],
            "Peripherals": ["KeyForge", "LumaTech", "PixelCraft"],
            "Smart Home": ["NovaSense", "LumaTech", "BrightNest"],
        },
        "adjectives": ["Wireless", "Pro", "Ultra", "Compact", "Smart", "Precision", "Noise-Canceling", "USB-C", "Foldable", "Studio"],
        "nouns": {
            "Audio": ["Headphones", "Earbuds", "Bluetooth Speaker", "Soundbar", "Microphone"],
            "Wearables": ["Smartwatch", "Fitness Tracker", "Sport Band", "Smart Ring", "GPS Watch"],
            "Accessories": ["Power Bank 20000mAh", "GaN Charger 65W", "USB-C Hub", "Wireless Pad", "Braided Cable"],
            "Peripherals": ["Mechanical Keyboard", "Ergonomic Mouse", "4K Webcam", "Monitor Light Bar", "Laptop Stand"],
            "Smart Home": ["Smart Plug Pack", "Wi-Fi Camera", "LED Strip Kit", "Air Sensor", "Video Doorbell"],
        },
        "suppliers": ["Shenzhen Apex Electronics Co.", "Taipei Nova Components", "Pacific Micro Assembly"],
    },
    "Apparel & Fashion": {
        "code": "APP", "count": 90, "price_range": (18.0, 210.0), "margin_range": (0.54, 0.68),
        "weight_range": (0.20, 1.4), "return_prob": 0.125,
        "subs": {
            "Outerwear": ["UrbanThread", "NordCoast", "PeakWeave"],
            "Footwear": ["StrideLabs", "UrbanThread", "TrailPeak"],
            "Activewear": ["AuraFit", "FlexForm", "PulseWear"],
            "Casual Wear": ["UrbanThread", "CottonCraft", "Solstice"],
            "Bags & Packs": ["NomadCarry", "UrbanThread", "RidgePack"],
        },
        "adjectives": ["Classic", "Slim-Fit", "Waterproof", "Organic Cotton", "Lightweight", "Merino", "All-Season", "Relaxed", "Thermal", "Minimalist"],
        "nouns": {
            "Outerwear": ["Shell Jacket", "Puffer Vest", "Trench Coat", "Fleece Pullover", "Parka"],
            "Footwear": ["Running Sneakers", "Canvas Low-Tops", "Chelsea Boots", "Trail Shoes", "Slip-On Loafers"],
            "Activewear": ["Performance Tee", "Training Shorts", "Yoga Leggings", "Zip Hoodie", "Track Pants"],
            "Casual Wear": ["Oxford Shirt", "Knit Sweater", "Chino Trousers", "Denim Jacket", "Midi Dress"],
            "Bags & Packs": ["Commuter Backpack", "Weekender Duffel", "Crossbody Sling", "Tote Bag", "Laptop Sleeve"],
        },
        "suppliers": ["Porto Loom Textiles", "Hanoi Crest Apparel Ltd.", "Izmir Modern Knitwear"],
    },
    "Home & Kitchen": {
        "code": "HOM", "count": 80, "price_range": (16.0, 329.0), "margin_range": (0.46, 0.60),
        "weight_range": (0.40, 7.5), "return_prob": 0.055,
        "subs": {
            "Kitchen Appliances": ["BrewCraft", "ChefNest", "NordicHome"],
            "Cookware": ["IronHearth", "ChefNest", "CulinaryArt"],
            "Bedding & Bath": ["CloudLoom", "NordicHome", "PureRest"],
            "Lighting": ["LumaHome", "NordicHome", "WarmGlow"],
            "Storage & Decor": ["CraftNest", "NordicHome", "TidySpace"],
        },
        "adjectives": ["Ceramic", "Stainless Steel", "Bamboo", "Matte Black", "Insulated", "HEPA", "Digital", "Handwoven", "Ergonomic", "Artisan"],
        "nouns": {
            "Kitchen Appliances": ["Pour-Over Kettle", "Espresso Maker", "Air Fryer", "Blender Pro", "Coffee Grinder"],
            "Cookware": ["Cast Iron Skillet", "Chef Knife 8-inch", "Dutch Oven", "Nonstick Pan Set", "Cutting Board"],
            "Bedding & Bath": ["Linen Duvet Set", "Memory Foam Pillow", "Cotton Towel Set", "Weighted Blanket", "Bath Robe"],
            "Lighting": ["Desk Lamp", "Floor Lamp", "Pendant Light", "Bedside Sconce", "Dimmer Torch"],
            "Storage & Decor": ["Wall Shelf Set", "Woven Basket", "Pantry Canisters", "Picture Frame", "Entryway Tray"],
        },
        "suppliers": ["Bergen Homeware GmbH", "Guadalajara Ceramic Studio", "Osaka Living Goods"],
    },
    "Beauty & Personal Care": {
        "code": "BTY", "count": 65, "price_range": (12.0, 155.0), "margin_range": (0.62, 0.76),
        "weight_range": (0.08, 0.8), "return_prob": 0.035,
        "subs": {
            "Skincare": ["PureGlow", "DermaBotanics", "VerveSkin"],
            "Haircare": ["SilkRoot", "PureGlow", "BotaniHair"],
            "Grooming": ["BladeCraft", "VerveMen", "PureGlow"],
            "Fragrance": ["AtelierNote", "SolisScent", "VelvetMist"],
        },
        "adjectives": ["Hydrating", "Vitamin C", "Botanical", "Gentle", "Revitalizing", "SPF 50", "Deep-Clean", "Nourishing", "Matte", "Signature"],
        "nouns": {
            "Skincare": ["Facial Serum", "Daily Moisturizer", "Cleansing Balm", "Eye Cream", "Clay Mask"],
            "Haircare": ["Repair Shampoo", "Leave-In Conditioner", "Scalp Oil", "Ionic Hair Dryer", "Thermal Brush"],
            "Grooming": ["Beard Trimmer", "Electric Shaver", "Charcoal Wash", "Post-Shave Lotion", "Nail Care Kit"],
            "Fragrance": ["Eau de Parfum 50ml", "Travel Spray Set", "Discovery Trio", "Woody Mist", "Citrus Cologne"],
        },
        "suppliers": ["Lyon Botanical Labs", "Seoul Derma Formulations", "Milan Essence Group"],
    },
    "Sports & Outdoors": {
        "code": "SPT", "count": 60, "price_range": (14.0, 399.0), "margin_range": (0.44, 0.59),
        "weight_range": (0.25, 11.0), "return_prob": 0.055,
        "subs": {
            "Fitness": ["AuraFit", "IronCore", "FlexForm"],
            "Camping & Hiking": ["TrailPeak", "SummitGear", "WildRidge"],
            "Cycling": ["VeloEdge", "TrailPeak", "RoadPulse"],
            "Hydration": ["HydroPeak", "TrailPeak", "PureFlow"],
        },
        "adjectives": ["Heavy-Duty", "Ultralight", "All-Weather", "Pro-Grip", "Adjustable", "Compact", "Reflective", "Insulated", "Carbon", "Reinforced"],
        "nouns": {
            "Fitness": ["Yoga Mat 6mm", "Kettlebell", "Resistance Band Set", "Jump Rope", "Foam Roller"],
            "Camping & Hiking": ["2-Person Tent", "Sleeping Bag", "Trekking Poles", "Headlamp 500lm", "Camp Stove"],
            "Cycling": ["Bike Helmet", "LED Tail Light", "Frame Bag", "Floor Pump", "U-Lock"],
            "Hydration": ["Water Bottle 32oz", "Hydration Vest", "Travel Tumbler", "Soft Flask Pack", "Filter Bottle"],
        },
        "suppliers": ["Denver Alpine Manufacturing", "Taichung Cycle Works", "Gothenburg Outdoor AB"],
    },
    "Books & Stationery": {
        "code": "BKS", "count": 45, "price_range": (8.0, 62.0), "margin_range": (0.50, 0.65),
        "weight_range": (0.15, 1.5), "return_prob": 0.022,
        "subs": {
            "Notebooks & Planners": ["PaperMint", "InkCraft", "GridStudio"],
            "Art & Design": ["ChromaFlow", "InkCraft", "AtelierPad"],
            "Books & Guides": ["NorthStar Press", "InsightBooks", "CraftPress"],
            "Desk Supplies": ["TidyDesk", "PaperMint", "InkCraft"],
        },
        "adjectives": ["Hardcover", "Dot-Grid", "Archival", "Daily", "Weekly", "Illustrated", "Refillable", "Leatherette", "Pocket", "Essential"],
        "nouns": {
            "Notebooks & Planners": ["Journal A5", "Productivity Planner", "Lay-Flat Notebook", "Goal Tracker", "Sketch Diary"],
            "Art & Design": ["Watercolor Set", "Fineliner Pack", "Brush Marker Set", "Drawing Pad", "Calligraphy Kit"],
            "Books & Guides": ["Data Design Handbook", "Culinary Guide", "Travel Atlas", "Modern Architecture", "Mindful Living"],
            "Desk Supplies": ["Fountain Pen", "Brass Pen Holder", "Sticky Note Set", "Desk Mat Felt", "Bookend Pair"],
        },
        "suppliers": ["Munich Print & Bindery", "Kyoto Paper Co.", "Dublin Press House"],
    },
    "Toys & Games": {
        "code": "TOY", "count": 40, "price_range": (12.0, 139.0), "margin_range": (0.48, 0.62),
        "weight_range": (0.20, 2.8), "return_prob": 0.032,
        "subs": {
            "Board Games": ["TableTopia", "DiceForge", "KiddoPlay"],
            "STEM & Building": ["BrickLab", "KiddoPlay", "SparkMinds"],
            "Puzzles": ["PieceCraft", "TableTopia", "VistaPuzzle"],
            "Kids Play": ["KiddoPlay", "WonderNest", "SoftPaws"],
        },
        "adjectives": ["Strategy", "Deluxe", "1000-Piece", "Wooden", "Magnetic", "Family", "Creative", "Junior", "Collector", "Educational"],
        "nouns": {
            "Board Games": ["Card Game", "Adventure Board Game", "Trivia Edition", "Chess Set", "Tile Game"],
            "STEM & Building": ["Robotics Kit", "Block Set", "Circuit Explorer", "Solar Rover Kit", "Geo Tiles"],
            "Puzzles": ["Landscape Puzzle", "City Map Puzzle", "3D Globe Puzzle", "Botanical Puzzle", "Mystery Puzzle"],
            "Kids Play": ["Plush Bear", "Balance Board", "Play Kitchen Set", "Art Easel", "Story Dice"],
        },
        "suppliers": ["Nuremberg Toy Works", "Gdansk Wooden Crafts", "Shenzhen PlayTech"],
    },
    "Pet Supplies": {
        "code": "PET", "count": 35, "price_range": (10.0, 169.0), "margin_range": (0.52, 0.66),
        "weight_range": (0.15, 5.2), "return_prob": 0.038,
        "subs": {
            "Comfort & Beds": ["PetHaven", "CozyPaws", "TailCraft"],
            "Feeding": ["PetHaven", "PureBowl", "SmartPet"],
            "Walk & Travel": ["TrailPaws", "PetHaven", "TailCraft"],
            "Play & Groom": ["CozyPaws", "TailCraft", "FurGlow"],
        },
        "adjectives": ["Orthopedic", "Washable", "No-Pull", "Automatic", "Interactive", "Reflective", "Ceramic", "Slow-Feed", "Breathable", "Durable"],
        "nouns": {
            "Comfort & Beds": ["Dog Bed Medium", "Cat Cave Lounger", "Sofa Blanket", "Cooling Mat", "Pet Crate Pad"],
            "Feeding": ["Water Fountain", "Elevated Bowl Set", "Smart Feeder", "Treat Jar", "Travel Bowl"],
            "Walk & Travel": ["Harness", "Rope Leash", "Car Seat Cover", "Carrier Backpack", "ID Collar"],
            "Play & Groom": ["Rope Toy Pack", "Cat Scratcher", "Slicker Brush", "Puzzle Feeder", "Grooming Glove"],
        },
        "suppliers": ["Portland Pet Goods", "Brno Textile Pets", "Suzhou PawCare Ltd."],
    },
}


def build_products(rng: np.random.Generator) -> Tuple[pd.DataFrame, Dict[str, float]]:
    records = []
    return_probs_map: Dict[str, float] = {}
    prod_idx = 1

    launch_start = pd.Timestamp("2020-01-15")
    launch_end = pd.Timestamp("2025-07-01")
    launch_span = (launch_end - launch_start).days

    for cat, spec in CATEGORY_SPECS.items():
        subs = list(spec["subs"].keys())
        used_names = set()
        for j in range(spec["count"]):
            pid = f"PROD-{prod_idx:04d}"
            sub = subs[j % len(subs)]
            brand = str(rng.choice(spec["subs"][sub]))
            adj = str(rng.choice(spec["adjectives"]))
            noun = str(rng.choice(spec["nouns"][sub]))
            variant_tag = ""
            name = f"{brand} {adj} {noun}"
            k = 2
            while name in used_names:
                variant_tag = f" v{k}" if k < 4 else f" Edition {k}"
                name = f"{brand} {adj} {noun}{variant_tag}"
                k += 1
            used_names.add(name)

            lo, hi = spec["price_range"]
            # Log-uniform pricing feels realistic for retail catalogs
            raw_price = float(np.exp(rng.uniform(np.log(lo), np.log(hi))))
            # Round to realistic retail endings (.99 / .49 / .00)
            base_int = int(raw_price)
            ending = float(rng.choice([0.99, 0.99, 0.99, 0.49, 0.00]))
            price = max(round(base_int + ending, 2), round(lo, 2))

            mlo, mhi = spec["margin_range"]
            margin = float(rng.uniform(mlo, mhi))
            cost = round(price * (1.0 - margin), 2)
            actual_margin_pct = round((price - cost) / price * 100.0, 2)

            wlo, whi = spec["weight_range"]
            weight = round(float(rng.uniform(wlo, whi)), 2)

            # Mostly well-rated products (3.8-4.9) with a few lower-rated ones
            rating = round(float(np.clip(rng.normal(4.35, 0.42), 2.8, 4.9)), 1)
            reviews = int(np.exp(rng.uniform(np.log(12), np.log(950))))

            # Most launched before 2024 so full 2-yr history exists; ~20% launched in 2024-2025
            if rng.random() < 0.80:
                ld = launch_start + timedelta(days=int(rng.integers(0, (pd.Timestamp("2023-12-15") - launch_start).days)))
            else:
                ld = pd.Timestamp("2024-01-05") + timedelta(days=int(rng.integers(0, (launch_end - pd.Timestamp("2024-01-05")).days)))

            is_disc = "Yes" if rng.random() < 0.05 else "No"
            supplier = str(rng.choice(spec["suppliers"]))
            sku = f"{spec['code']}-{sub[:3].upper().replace(' ', '')}-{prod_idx:04d}"

            records.append({
                "product_id": pid,
                "sku": sku,
                "product_name": name,
                "category": cat,
                "sub_category": sub,
                "brand": brand,
                "unit_cost_usd": cost,
                "unit_price_usd": price,
                "gross_margin_pct": actual_margin_pct,
                "weight_kg": weight,
                "rating_avg": rating,
                "review_count": reviews,
                "launch_date": ld.strftime("%Y-%m-%d"),
                "is_discontinued": is_disc,
                "supplier_name": supplier,
            })
            return_probs_map[pid] = spec["return_prob"]
            prod_idx += 1

    return pd.DataFrame(records), return_probs_map


# ---------------------------------------------------------------------------
# 4. INVENTORY (500 products x 3 regional fulfillment centers = 1,500 rows)
# ---------------------------------------------------------------------------
WAREHOUSES = [
    ("WH-NA", "Newark, US", "North America"),
    ("WH-EU", "Rotterdam, NL", "Europe"),
    ("WH-APAC", "Singapore, SG", "Asia-Pacific"),
]


def build_inventory(rng: np.random.Generator, products_df: pd.DataFrame) -> pd.DataFrame:
    records = []
    inv_idx = 1
    snapshot = pd.Timestamp("2025-12-31")
    for _, p in products_df.iterrows():
        disc = p["is_discontinued"] == "Yes"
        for wh_code, wh_city, wh_region in WAREHOUSES:
            if disc:
                on_hand = int(rng.choice([0, 0, 0, 3, 8]))
                reserved = 0
                safety = 0
                reorder_lvl = 0
                reorder_qty = 0
                status = "Discontinued"
                next_restock = None
            else:
                roll = rng.random()
                safety = int(rng.integers(4, 14))
                reorder_lvl = safety + int(rng.integers(6, 18))
                reorder_qty = int(rng.choice([25, 40, 50, 75, 100]))
                if roll < 0.04:
                    on_hand = 0
                elif roll < 0.16:
                    on_hand = int(rng.integers(2, max(3, reorder_lvl)))
                elif roll < 0.88:
                    on_hand = int(rng.integers(reorder_lvl + 3, reorder_lvl + 65))
                else:
                    on_hand = int(rng.integers(reorder_lvl + 75, reorder_lvl + 140))
                reserved = int(rng.integers(0, min(8, on_hand + 1))) if on_hand > 0 else 0
                avail = on_hand - reserved
                if on_hand == 0:
                    status = "Out of Stock"
                elif avail <= reorder_lvl:
                    status = "Low Stock"
                elif avail > reorder_lvl + 70:
                    status = "Overstock"
                else:
                    status = "In Stock"
                next_restock = (snapshot + timedelta(days=int(rng.integers(4, 28)))).strftime("%Y-%m-%d") if status in ("Out of Stock", "Low Stock") else None

            avail = on_hand - reserved
            lead_time = int(rng.integers(5, 42))
            last_restock = (snapshot - timedelta(days=int(rng.integers(3, 95)))).strftime("%Y-%m-%d")
            cost = float(p["unit_cost_usd"])
            inv_val = round(on_hand * cost, 2)

            records.append({
                "inventory_id": f"INV-{inv_idx:05d}",
                "product_id": p["product_id"],
                "warehouse_code": wh_code,
                "warehouse_city": wh_city,
                "warehouse_region": wh_region,
                "stock_on_hand": on_hand,
                "stock_reserved": reserved,
                "stock_available": avail,
                "safety_stock": safety,
                "reorder_level": reorder_lvl,
                "reorder_quantity": reorder_qty,
                "lead_time_days": lead_time,
                "unit_cost_usd": cost,
                "inventory_value_usd": inv_val,
                "last_restock_date": last_restock,
                "next_restock_date": next_restock,
                "stock_status": status,
                "snapshot_date": "2025-12-31",
            })
            inv_idx += 1
    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# 5. MARKETING (240 campaigns across 24 months: 2024-01 to 2025-12)
# ---------------------------------------------------------------------------
def build_marketing(rng: np.random.Generator) -> pd.DataFrame:
    channels = [
        ("Paid Search", (0.025, 0.055), (0.032, 0.055), (0.70, 1.45), (3.2, 5.4)),
        ("Paid Social - Meta", (0.011, 0.024), (0.018, 0.036), (0.45, 1.10), (2.4, 4.3)),
        ("Paid Social - TikTok", (0.009, 0.022), (0.012, 0.028), (0.35, 0.85), (1.9, 3.6)),
        ("YouTube Video", (0.005, 0.013), (0.008, 0.020), (0.30, 0.75), (1.6, 3.1)),
        ("Email CRM", (0.035, 0.075), (0.045, 0.085), (0.08, 0.22), (6.5, 12.0)),
        ("Affiliate", (0.018, 0.038), (0.030, 0.060), (0.40, 0.90), (4.2, 7.5)),
        ("Display Retargeting", (0.004, 0.010), (0.015, 0.032), (0.25, 0.65), (2.0, 3.8)),
        ("Influencer", (0.015, 0.035), (0.020, 0.045), (0.50, 1.25), (2.5, 5.2)),
    ]
    themes = {
        1: "New Year Reset", 2: "Winter Clearance", 3: "Spring Launch", 4: "Easter Promo",
        5: "May Essentials", 6: "Mid-Year Kickoff", 7: "Summer Mega Sale", 8: "Back to Routine",
        9: "Fall Collection", 10: "Pre-Holiday Warmup", 11: "Black Friday & Cyber", 12: "Holiday Gift Guide",
    }
    region_country = [
        ("North America", "US"), ("North America", "CA"), ("Europe", "GB"),
        ("Europe", "DE"), ("Europe", "FR"), ("Europe", "NL"),
        ("Asia-Pacific", "AU"), ("Asia-Pacific", "JP"), ("Asia-Pacific", "SG"),
        ("Global", None), ("Global", None), ("Latin America", "BR"), ("Middle East", "AE"),
    ]

    records = []
    cmp_idx = 1
    for year in (2024, 2025):
        yr_mult = 1.0 if year == 2024 else 1.18  # scaled budget in year 2
        for month in range(1, 13):
            season_mult = 1.55 if month == 11 else (1.40 if month == 12 else (1.20 if month == 7 else (0.85 if month in (1, 2) else 1.0)))
            m_start = pd.Timestamp(year, month, 1)
            m_end = m_start + pd.offsets.MonthEnd(0)
            # 10 campaigns per month
            for c_i in range(10):
                ch_name, ctr_r, cvr_r, cpc_r, roas_r = channels[(c_i + month) % len(channels)]
                reg, tcc = region_country[int(rng.integers(0, len(region_country)))]
                s_offset = int(rng.integers(0, 8))
                start_d = m_start + timedelta(days=s_offset)
                dur = int(rng.integers(10, max(12, (m_end - start_d).days + 1)))
                end_d = min(start_d + timedelta(days=dur), m_end)

                # Budgets calibrated to GlobalShop Online's ~$7.1M 2-yr net revenue (~14% ad spend ratio)
                base_budget = 1100 if ch_name == "Email CRM" else rng.uniform(1800, 5800)
                budget = round(float(base_budget * yr_mult * season_mult), 2)
                spend = round(float(budget * rng.uniform(0.84, 1.09)), 2)

                cpc = float(rng.uniform(*cpc_r))
                clicks = max(50, int(round(spend / cpc)))
                ctr = float(rng.uniform(*ctr_r))
                impressions = max(clicks * 5, int(round(clicks / ctr)))
                cvr = float(rng.uniform(*cvr_r))
                conversions = max(5, int(round(clicks * cvr)))
                roas = float(rng.uniform(*roas_r))
                attr_rev = round(spend * roas, 2)

                actual_ctr = round(clicks / impressions * 100.0, 2)
                actual_cpc = round(spend / clicks, 2)
                actual_cpa = round(spend / conversions, 2)
                actual_roas = round(attr_rev / spend, 2)

                target_lbl = tcc if tcc else "Global"
                status = "Active" if (year == 2025 and month == 12 and c_i >= 7) else "Completed"

                records.append({
                    "campaign_id": f"CMP-{cmp_idx:04d}",
                    "campaign_name": f"{year} {themes[month]} - {ch_name} ({target_lbl})",
                    "channel": ch_name,
                    "target_region": reg,
                    "target_country_code": tcc,
                    "start_date": start_d.strftime("%Y-%m-%d"),
                    "end_date": end_d.strftime("%Y-%m-%d"),
                    "budget_usd": budget,
                    "spend_usd": spend,
                    "impressions": impressions,
                    "clicks": clicks,
                    "conversions": conversions,
                    "attributed_revenue_usd": attr_rev,
                    "ctr_pct": actual_ctr,
                    "cpc_usd": actual_cpc,
                    "cpa_usd": actual_cpa,
                    "roas": actual_roas,
                    "campaign_status": status,
                })
                cmp_idx += 1

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# 6-9. ORDERS, ORDER_ITEMS, PAYMENTS, RETURNS
# ---------------------------------------------------------------------------
def build_order_date_pool(rng: np.random.Generator, n_orders: int) -> List[pd.Timestamp]:
    all_days = pd.date_range(START_DATE, END_DATE, freq="D")
    weights = []
    for d in all_days:
        # 20% YoY growth
        w = 1.0 if d.year == 2024 else 1.20
        # Monthly seasonality
        m_map = {
            1: 0.78, 2: 0.80, 3: 0.92, 4: 0.95, 5: 1.02, 6: 0.98,
            7: 1.15, 8: 0.96, 9: 1.04, 10: 1.08, 11: 1.52, 12: 1.44,
        }
        w *= m_map[d.month]
        # Black Friday / Cyber Monday spike
        if (d.year == 2024 and d.month == 11 and 27 <= d.day <= 30) or (d.year == 2024 and d.month == 12 and d.day == 2):
            w *= 2.1
        if (d.year == 2025 and d.month == 11 and 26 <= d.day <= 30) or (d.year == 2025 and d.month == 12 and d.day == 1):
            w *= 2.1
        # Day-of-week bump (Fri-Sun slightly busier)
        if d.dayofweek in (4, 5, 6):
            w *= 1.12
        weights.append(w)

    probs = np.array(weights, dtype=float)
    probs /= probs.sum()
    chosen = rng.choice(len(all_days), size=n_orders, p=probs)
    chosen.sort()  # chronological order IDs look super clean!
    return [all_days[i] for i in chosen]


def build_transactions(
    rng: np.random.Generator,
    countries_df: pd.DataFrame,
    customers_df: pd.DataFrame,
    products_df: pd.DataFrame,
    marketing_df: pd.DataFrame,
    return_probs_map: Dict[str, float],
    n_orders: int = 20000,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    country_lookup = countries_df.set_index("country_code").to_dict("index")
    prod_ids = products_df["product_id"].to_numpy()
    prod_prices = products_df.set_index("product_id")["unit_price_usd"].to_dict()
    prod_costs = products_df.set_index("product_id")["unit_cost_usd"].to_dict()
    prod_launch = pd.to_datetime(products_df.set_index("product_id")["launch_date"]).to_dict()

    # Popularity skew across products (Pareto-like realistic demand)
    raw_pop = rng.lognormal(mean=0.0, sigma=0.75, size=len(prod_ids))
    prod_probs_base = raw_pop / raw_pop.sum()

    # Customer order propensity (some loyal repeat buyers, some one-time)
    cust_activity = rng.lognormal(mean=0.0, sigma=0.82, size=len(customers_df))
    cust_signups = pd.to_datetime(customers_df["signup_date"]).to_numpy()
    cust_ids = customers_df["customer_id"].to_numpy()
    cust_cc = customers_df["country_code"].to_numpy()
    cust_city = customers_df["city"].to_numpy()

    # Pre-index marketing campaigns by (year, month)
    mkt_by_ym: Dict[Tuple[int, int], List[str]] = {}
    for _, m in marketing_df.iterrows():
        sd = pd.Timestamp(m["start_date"])
        mkt_by_ym.setdefault((sd.year, sd.month), []).append(m["campaign_id"])

    order_dates = build_order_date_pool(rng, n_orders)

    # Pre-select customer for each order respecting signup_date <= order_date
    cust_orders_count = np.zeros(len(customers_df), dtype=int)
    cust_total_spend = np.zeros(len(customers_df), dtype=float)
    cust_last_order: List[pd.Timestamp | None] = [None] * len(customers_df)

    # Sort customers by signup date for fast eligible slicing
    signup_order = np.argsort(cust_signups)
    sorted_signups = cust_signups[signup_order]
    sorted_activity = cust_activity[signup_order]
    sorted_cum_act = np.cumsum(sorted_activity)

    # Pre-index products sorted by launch date for eligible product slicing
    prod_launch_arr = np.array([prod_launch[p] for p in prod_ids], dtype="datetime64[ns]")
    prod_launch_order = np.argsort(prod_launch_arr)
    sorted_prod_launch = prod_launch_arr[prod_launch_order]
    sorted_prod_probs = prod_probs_base[prod_launch_order]
    sorted_prod_cum = np.cumsum(sorted_prod_probs)

    payment_methods = [
        ("Credit Card - Visa", "Visa", 0.31, 0.029, 0.30),
        ("Credit Card - Mastercard", "Mastercard", 0.23, 0.029, 0.30),
        ("PayPal", None, 0.16, 0.034, 0.49),
        ("Apple Pay", "Visa", 0.09, 0.026, 0.25),
        ("Debit Card", "Debit", 0.07, 0.018, 0.20),
        ("Google Pay", "Mastercard", 0.06, 0.026, 0.25),
        ("Buy Now Pay Later (Klarna)", None, 0.05, 0.040, 0.35),
        ("Bank Transfer", None, 0.03, 0.008, 0.00),
    ]
    pm_probs = np.array([x[2] for x in payment_methods])

    cancel_reasons = [
        "Changed Mind", "Found Better Price", "Ordered by Mistake",
        "Shipping Delay", "Payment Issue", "Duplicate Order",
    ]
    cancel_probs = [0.30, 0.22, 0.18, 0.12, 0.10, 0.08]

    return_reasons = [
        "Size/Fit Issue", "Defective/Damaged", "Item Not as Described",
        "Changed Mind", "Arrived Too Late", "Wrong Item Sent", "Found Better Price",
    ]
    return_reason_probs = [0.32, 0.20, 0.14, 0.14, 0.08, 0.06, 0.06]

    return_comments = {
        "Size/Fit Issue": [
            "Runs a bit smaller than the size chart suggested.",
            "Ordered medium but needed a large; quality is good otherwise.",
            "Fit was tighter than expected across the shoulders.",
            "Shoe width felt narrow, returning for a different size.",
            "Too loose around the waist, easy return process.",
        ],
        "Defective/Damaged": [
            "Item stopped working after two days of normal use.",
            "Arrived with a visible scratch on the main surface.",
            "Packaging was crushed and product inside was cracked.",
            "Battery does not hold a full charge as advertised.",
            "Zipper broke on the first day I wore it.",
        ],
        "Item Not as Described": [
            "Color looks quite different in person than in the photos.",
            "Material feels thinner than what the listing described.",
            "Missing an accessory that I thought was included.",
            "Dimensions were smaller than expected for my space.",
            "Product features did not match my expectations.",
        ],
        "Changed Mind": [
            "No longer need this item, never opened the box.",
            "Decided to go with a different style for my setup.",
            "Bought it as a gift but picked something else instead.",
            "Just changed my mind after ordering.",
            "Ended up not needing it right now.",
        ],
        "Arrived Too Late": [
            "Needed this for a weekend trip and it arrived Monday.",
            "Delivery missed the birthday party date, unfortunately.",
            "Shipping took longer than the estimated window.",
            "Already bought a local replacement before it showed up.",
        ],
        "Wrong Item Sent": [
            "Received the wrong color variation in my package.",
            "Box had a completely different item inside.",
            "Wrong size was packed compared to my confirmation email.",
        ],
        "Found Better Price": [
            "Found the same style cheaper during a local sale.",
            "Price dropped right after my order, returning to rebuy.",
            "Saw a better bundle deal elsewhere.",
        ],
    }

    sales_channels = ["Web Desktop", "Mobile Web", "iOS App", "Android App", "Marketplace"]
    sc_probs = [0.34, 0.24, 0.20, 0.14, 0.08]

    orders_rows = []
    items_rows = []
    payments_rows = []
    returns_rows = []

    oi_idx = 1
    ret_idx = 1
    last_day = pd.Timestamp("2025-12-31")

    for i, od in enumerate(order_dates):
        oid = f"ORD-{i + 1:06d}"

        # Eligible customers with signup_date <= od
        od64 = np.datetime64(od)
        c_end = int(np.searchsorted(sorted_signups, od64, side="right"))
        if c_end <= 0:
            c_end = 1
        r_c = rng.uniform(0.0, sorted_cum_act[c_end - 1])
        c_pos = int(np.searchsorted(sorted_cum_act[:c_end], r_c))
        c_idx = int(signup_order[min(c_pos, c_end - 1)])

        cid = str(cust_ids[c_idx])
        cc = str(cust_cc[c_idx])
        city = str(cust_city[c_idx])
        c_info = country_lookup[cc]

        # Timestamp
        hour = int(rng.choice(range(24), p=[
            0.015, 0.010, 0.008, 0.007, 0.008, 0.012, 0.022, 0.032,
            0.045, 0.055, 0.062, 0.065, 0.068, 0.064, 0.060, 0.058,
            0.060, 0.064, 0.068, 0.072, 0.062, 0.042, 0.025, 0.016,
        ]))
        minute = int(rng.integers(0, 60))
        second = int(rng.integers(0, 60))
        order_ts = f"{od.strftime('%Y-%m-%d')} {hour:02d}:{minute:02d}:{second:02d}"

        # Attribution (45% campaign-attributed)
        ym_camps = mkt_by_ym.get((od.year, od.month), [])
        campaign_id = str(rng.choice(ym_camps)) if (ym_camps and rng.random() < 0.45) else None

        # Promo code & discount environment
        promo_code = None
        base_disc = 0.0
        if od.month == 11 and od.day >= 22:
            if rng.random() < 0.58:
                promo_code = "BFCM20"
                base_disc = 0.20
        elif od.month == 12 and od.day <= 24:
            if rng.random() < 0.40:
                promo_code = "HOLIDAY15"
                base_disc = 0.15
        elif od.month == 7:
            if rng.random() < 0.35:
                promo_code = "SUMMER15"
                base_disc = 0.15
        elif cust_orders_count[c_idx] == 0 and rng.random() < 0.25:
            promo_code = "WELCOME10"
            base_disc = 0.10
        elif rng.random() < 0.12:
            promo_code = str(rng.choice(["VIP10", "SAVE5", "FREESHIP"]))
            base_disc = 0.10 if promo_code == "VIP10" else (0.05 if promo_code == "SAVE5" else 0.0)

        # Number of distinct items (avg ~2.54 -> ~50,800 order_items!)
        n_items = int(rng.choice([1, 2, 3, 4, 5], p=[0.20, 0.32, 0.28, 0.14, 0.06]))
        p_end = int(np.searchsorted(sorted_prod_launch, od64, side="right"))
        if p_end < n_items:
            p_end = len(prod_ids)

        chosen_prods = []
        chosen_set = set()
        attempts = 0
        while len(chosen_prods) < n_items and attempts < 50:
            attempts += 1
            r_p = rng.uniform(0.0, sorted_prod_cum[p_end - 1])
            p_pos = int(np.searchsorted(sorted_prod_cum[:p_end], r_p))
            pid = str(prod_ids[prod_launch_order[min(p_pos, p_end - 1)]])
            if pid not in chosen_set:
                chosen_set.add(pid)
                chosen_prods.append(pid)

        # Build order items and accumulate exact totals
        gross_sub = 0.0
        disc_sub = 0.0
        net_sub = 0.0
        cogs_sub = 0.0
        qty_total = 0
        cur_order_items = []

        for pid in chosen_prods:
            qty = int(rng.choice([1, 2, 3, 4], p=[0.66, 0.23, 0.08, 0.03]))
            up = float(prod_prices[pid])
            uc = float(prod_costs[pid])
            # Item discount follows promo or occasional small markdown
            if base_disc > 0:
                dpct = base_disc
            else:
                dpct = float(rng.choice([0.0, 0.05, 0.10], p=[0.84, 0.10, 0.06]))

            gross_line = round(qty * up, 2)
            disc_line = round(gross_line * dpct, 2)
            net_line = round(gross_line - disc_line, 2)
            cost_line = round(qty * uc, 2)
            prof_line = round(net_line - cost_line, 2)

            gross_sub += gross_line
            disc_sub += disc_line
            net_sub += net_line
            cogs_sub += cost_line
            qty_total += qty

            oi_id = f"OI-{oi_idx:07d}"
            oi_idx += 1
            cur_order_items.append({
                "order_item_id": oi_id,
                "order_id": oid,
                "product_id": pid,
                "quantity": qty,
                "unit_price_usd": up,
                "unit_cost_usd": uc,
                "discount_pct": round(dpct, 2),
                "gross_line_amount_usd": gross_line,
                "discount_amount_usd": disc_line,
                "line_total_usd": net_line,
                "line_cost_usd": cost_line,
                "line_profit_usd": prof_line,
                "is_returned": "No",
            })

        gross_sub = round(gross_sub, 2)
        disc_sub = round(disc_sub, 2)
        net_sub = round(gross_sub - disc_sub, 2)
        cogs_sub = round(cogs_sub, 2)
        gross_prof = round(net_sub - cogs_sub, 2)

        free_thresh = float(c_info["free_shipping_threshold_usd"])
        base_ship = float(c_info["base_shipping_fee_usd"])
        shipping_fee = 0.00 if (net_sub >= free_thresh or promo_code == "FREESHIP") else base_ship
        vat_rate = float(c_info["vat_tax_rate"])
        tax_amt = round(net_sub * vat_rate, 2)
        order_total = round(net_sub + shipping_fee + tax_amt, 2)

        # Determine realistic order lifecycle status
        days_to_eoy = (last_day - od).days
        cancel_reason = None
        ship_date = None
        delivery_date = None

        if rng.random() < 0.064:
            status = "Cancelled"
            cancel_reason = str(rng.choice(cancel_reasons, p=cancel_probs))
        elif days_to_eoy <= 1:
            status = "Processing"
        elif days_to_eoy <= int(c_info["avg_delivery_days"]) + 1:
            status = "Shipped"
            s_days = int(rng.choice([1, 2]))
            sd = min(od + timedelta(days=s_days), last_day)
            ship_date = sd.strftime("%Y-%m-%d")
        else:
            s_days = int(rng.choice([1, 1, 2, 2, 3]))
            sd = od + timedelta(days=s_days)
            avg_d = int(c_info["avg_delivery_days"])
            d_days = max(1, int(round(rng.normal(avg_d, 1.3))))
            dd = min(sd + timedelta(days=d_days), last_day)
            ship_date = sd.strftime("%Y-%m-%d")
            delivery_date = dd.strftime("%Y-%m-%d")
            status = "Delivered"

        # Decide returns on Delivered orders using category-specific return probabilities
        order_refund_total = 0.0
        returned_count = 0
        if status == "Delivered":
            dd_ts = pd.Timestamp(delivery_date)
            for item in cur_order_items:
                rp = return_probs_map.get(item["product_id"], 0.05)
                if rng.random() < rp:
                    # Return this line item (if delivery was at least 5 days before EOY)
                    max_wait = max(1, (last_day - dd_ts).days)
                    if max_wait < 4:
                        continue
                    req_offset = int(rng.integers(2, min(30, max_wait) + 1))
                    req_dt = dd_ts + timedelta(days=req_offset)
                    comp_offset = int(rng.integers(2, 10))
                    comp_dt = req_dt + timedelta(days=comp_offset)
                    if comp_dt > last_day:
                        comp_date_str = None
                        ret_status = str(rng.choice(["Approved", "In Transit"]))
                    else:
                        comp_date_str = comp_dt.strftime("%Y-%m-%d")
                        ret_status = "Completed"

                    r_reason = str(rng.choice(return_reasons, p=return_reason_probs))
                    if r_reason == "Defective/Damaged":
                        cond = str(rng.choice(["Damaged", "Opened - Like New"], p=[0.85, 0.15]))
                    elif r_reason in ("Changed Mind", "Found Better Price"):
                        cond = str(rng.choice(["Unopened/New", "Opened - Like New"], p=[0.65, 0.35]))
                    else:
                        cond = str(rng.choice(["Unopened/New", "Opened - Like New", "Used"], p=[0.40, 0.45, 0.15]))
                    restockable = "No" if cond in ("Damaged", "Used") else "Yes"

                    # Full line return keeps reconciliation crystal-clear
                    q_ret = int(item["quantity"])
                    ref_sub = float(item["line_total_usd"])
                    ref_tax = round(ref_sub * vat_rate, 2)
                    ref_amt = round(ref_sub + ref_tax, 2)
                    ref_method = str(rng.choice(["Original Payment Method", "Store Credit"], p=[0.82, 0.18]))
                    comment = str(rng.choice(return_comments[r_reason]))

                    item["is_returned"] = "Yes"
                    returned_count += 1
                    order_refund_total += ref_amt

                    returns_rows.append({
                        "return_id": f"RET-{ret_idx:05d}",
                        "order_id": oid,
                        "order_item_id": item["order_item_id"],
                        "customer_id": cid,
                        "product_id": item["product_id"],
                        "return_request_date": req_dt.strftime("%Y-%m-%d"),
                        "return_completed_date": comp_date_str,
                        "quantity_returned": q_ret,
                        "return_reason": r_reason,
                        "item_condition": cond,
                        "restockable": restockable,
                        "return_status": ret_status,
                        "refund_subtotal_usd": ref_sub,
                        "refund_tax_usd": ref_tax,
                        "refund_amount_usd": ref_amt,
                        "refund_method": ref_method,
                        "customer_comment": comment,
                    })
                    ret_idx += 1

            order_refund_total = round(order_refund_total, 2)
            if returned_count == len(cur_order_items):
                status = "Returned"
            elif returned_count > 0:
                status = "Partially Returned"

        # Payment record (1:1 with order)
        pm_choice_idx = int(rng.choice(len(payment_methods), p=pm_probs))
        pm_name, card_brand, _, fee_pct, fee_fixed = payment_methods[pm_choice_idx]
        pay_date = od if pm_name != "Bank Transfer" else min(od + timedelta(days=int(rng.integers(0, 3))), last_day)
        installments = 4 if "Klarna" in pm_name else 1
        txn_ref = f"TXN-{rng.integers(0x10000000, 0xFFFFFFFF):08X}{i % 100:02d}"

        if status == "Cancelled":
            if rng.random() < 0.70:
                p_status = "Refunded"
                amt_charged = order_total
                ref_amt_pay = order_total
                proc_fee = round(amt_charged * fee_pct + fee_fixed, 2)
            else:
                p_status = "Voided"
                amt_charged = 0.00
                ref_amt_pay = 0.00
                proc_fee = 0.00
        elif status == "Returned":
            p_status = "Refunded"
            amt_charged = order_total
            ref_amt_pay = order_refund_total
            proc_fee = round(amt_charged * fee_pct + fee_fixed, 2)
        elif status == "Partially Returned":
            p_status = "Partially Refunded"
            amt_charged = order_total
            ref_amt_pay = order_refund_total
            proc_fee = round(amt_charged * fee_pct + fee_fixed, 2)
        else:
            p_status = "Paid"
            amt_charged = order_total
            ref_amt_pay = 0.00
            proc_fee = round(amt_charged * fee_pct + fee_fixed, 2)

        net_collected = round(amt_charged - ref_amt_pay, 2)

        payments_rows.append({
            "payment_id": f"PAY-{i + 1:06d}",
            "order_id": oid,
            "customer_id": cid,
            "payment_date": pay_date.strftime("%Y-%m-%d"),
            "payment_method": pm_name,
            "card_brand": card_brand,
            "payment_status": p_status,
            "currency_code": str(c_info["currency_code"]),
            "order_total_usd": order_total,
            "amount_charged_usd": amt_charged,
            "refund_amount_usd": ref_amt_pay,
            "net_collected_usd": net_collected,
            "processing_fee_usd": proc_fee,
            "installments": installments,
            "transaction_ref": txn_ref,
        })

        orders_rows.append({
            "order_id": oid,
            "customer_id": cid,
            "order_date": od.strftime("%Y-%m-%d"),
            "order_timestamp": order_ts,
            "ship_date": ship_date,
            "delivery_date": delivery_date,
            "country_code": cc,
            "shipping_city": city,
            "sales_channel": str(rng.choice(sales_channels, p=sc_probs)),
            "campaign_id": campaign_id,
            "promo_code": promo_code,
            "order_status": status,
            "cancellation_reason": cancel_reason,
            "item_count": qty_total,
            "gross_subtotal_usd": gross_sub,
            "discount_amount_usd": disc_sub,
            "net_subtotal_usd": net_sub,
            "shipping_fee_usd": shipping_fee,
            "tax_amount_usd": tax_amt,
            "order_total_usd": order_total,
            "cogs_total_usd": cogs_sub,
            "gross_profit_usd": gross_prof,
            "warehouse_code": str(c_info["primary_warehouse"]),
        })

        items_rows.extend(cur_order_items)

        # Update customer RFM stats (exclude cancelled from spend/frequency)
        if status != "Cancelled":
            cust_orders_count[c_idx] += 1
            cust_total_spend[c_idx] += max(0.0, net_collected)
            cust_last_order[c_idx] = od

    # Enrich customers with realistic RFM-based segment, loyalty_tier, and is_active
    segments = []
    tiers = []
    actives = []
    for idx in range(len(customers_df)):
        cnt = int(cust_orders_count[idx])
        sp = float(cust_total_spend[idx])
        lo = cust_last_order[idx]
        recency = (last_day - lo).days if lo is not None else 999

        if sp >= 2000 or cnt >= 8:
            tier = "Platinum"
        elif sp >= 900 or cnt >= 5:
            tier = "Gold"
        elif sp >= 350 or cnt >= 2:
            tier = "Silver"
        else:
            tier = "Bronze"

        if cnt >= 6 and recency <= 180:
            seg = "VIP"
        elif cnt >= 2 and recency <= 180:
            seg = "Regular"
        elif cnt >= 1 and recency > 240:
            seg = "At-Risk"
        elif cnt == 0:
            seg = "Prospect"
        elif cnt == 1 and recency <= 120:
            seg = "New"
        else:
            seg = "Occasional"

        active = "No" if (recency > 365 and cnt > 0) else "Yes"
        segments.append(seg)
        tiers.append(tier)
        actives.append(active)

    customers_df = customers_df.copy()
    customers_df["customer_segment"] = segments
    customers_df["loyalty_tier"] = tiers
    customers_df["is_active"] = actives

    return (
        customers_df,
        pd.DataFrame(orders_rows),
        pd.DataFrame(items_rows),
        pd.DataFrame(payments_rows),
        pd.DataFrame(returns_rows),
    )


# ---------------------------------------------------------------------------
# DATA QUALITY INJECTION (CLEAN -> RAW for realistic cleaning exercises)
# ---------------------------------------------------------------------------
def inject_raw_issues(
    tables_clean: Dict[str, pd.DataFrame],
    rng: np.random.Generator,
) -> Tuple[Dict[str, pd.DataFrame], Dict[str, int]]:
    """
    Produces RAW versions containing deliberate, realistic data-quality issues:
    - Exact duplicate records across operational tables
    - Realistic missing values (NaN / blank)
    - Placeholder tokens ("N/A", "Unknown") in a handful of text fields
    - Inconsistent casing & leading/trailing whitespace
    - A small number of blanked derived revenue fields for recomputation practice
    Returns (raw_tables, injected_stats).
    """
    raw = {k: v.copy() for k, v in tables_clean.items()}
    stats: Dict[str, int] = {}

    def inject_nulls(df: pd.DataFrame, col: str, rate: float, label: str) -> None:
        n = int(len(df) * rate)
        valid_idx = df.index[df[col].notna()].to_numpy()
        if len(valid_idx) == 0 or n == 0:
            stats[label] = 0
            return
        n = min(n, len(valid_idx))
        chosen = rng.choice(valid_idx, size=n, replace=False)
        df.loc[chosen, col] = np.nan
        stats[label] = int(n)

    def inject_case_ws(df: pd.DataFrame, col: str, rate: float, label: str) -> None:
        n = int(len(df) * rate)
        valid_idx = df.index[df[col].notna()].to_numpy()
        if len(valid_idx) == 0 or n == 0:
            stats[label] = 0
            return
        n = min(n, len(valid_idx))
        chosen = rng.choice(valid_idx, size=n, replace=False)
        for ix in chosen:
            val = str(df.at[ix, col])
            mode = int(rng.integers(0, 4))
            if mode == 0:
                df.at[ix, col] = val.lower()
            elif mode == 1:
                df.at[ix, col] = val.upper()
            elif mode == 2:
                df.at[ix, col] = f"  {val} "
            else:
                df.at[ix, col] = f"{val}  "
        stats[label] = int(n)

    def add_duplicates(df: pd.DataFrame, count: int, label: str) -> pd.DataFrame:
        dup_rows = df.sample(n=count, random_state=int(rng.integers(1, 100000))).copy()
        out = pd.concat([df, dup_rows], ignore_index=True)
        # Shuffle only slightly by appending + sorting? Better keep mostly near bottom so Excel learners can spot them easily, or interleave randomly:
        out = out.sample(frac=1.0, random_state=int(rng.integers(1, 100000))).reset_index(drop=True)
        stats[label] = int(count)
        return out

    # --- Customers ---
    inject_nulls(raw["Customers"], "email", 0.032, "customers_null_email")
    inject_nulls(raw["Customers"], "phone", 0.048, "customers_null_phone")
    inject_nulls(raw["Customers"], "gender", 0.036, "customers_null_gender")
    inject_nulls(raw["Customers"], "date_of_birth", 0.025, "customers_null_dob")
    inject_nulls(raw["Customers"], "city", 0.022, "customers_null_city")
    inject_nulls(raw["Customers"], "postal_code", 0.028, "customers_null_postal")
    inject_case_ws(raw["Customers"], "email", 0.030, "customers_case_ws_email")
    inject_case_ws(raw["Customers"], "city", 0.025, "customers_case_ws_city")
    inject_case_ws(raw["Customers"], "country_code", 0.015, "customers_case_ws_country")
    # Placeholder tokens
    na_idx = rng.choice(raw["Customers"].index[raw["Customers"]["phone"].notna()].to_numpy(), size=25, replace=False)
    raw["Customers"].loc[na_idx, "phone"] = "N/A"
    stats["customers_placeholder_phone"] = 25
    unk_idx = rng.choice(raw["Customers"].index[raw["Customers"]["gender"].notna()].to_numpy(), size=20, replace=False)
    raw["Customers"].loc[unk_idx, "gender"] = "unknown"
    stats["customers_placeholder_gender"] = 20

    # --- Products ---
    inject_nulls(raw["Products"], "rating_avg", 0.032, "products_null_rating")
    inject_nulls(raw["Products"], "weight_kg", 0.024, "products_null_weight")
    inject_nulls(raw["Products"], "brand", 0.020, "products_null_brand")
    inject_case_ws(raw["Products"], "category", 0.040, "products_case_ws_category")

    # --- Orders ---
    inject_nulls(raw["Orders"], "shipping_city", 0.022, "orders_null_city")
    inject_nulls(raw["Orders"], "sales_channel", 0.018, "orders_null_channel")
    inject_case_ws(raw["Orders"], "order_status", 0.020, "orders_case_ws_status")
    # Blank out 25 derived order_total_usd cells (recomputable from subtotal + shipping + tax!)
    tot_idx = rng.choice(raw["Orders"].index.to_numpy(), size=25, replace=False)
    raw["Orders"].loc[tot_idx, "order_total_usd"] = np.nan
    stats["orders_blank_total_recomputable"] = 25

    # --- Order_Items ---
    lt_idx = rng.choice(raw["Order_Items"].index.to_numpy(), size=40, replace=False)
    raw["Order_Items"].loc[lt_idx, "line_total_usd"] = np.nan
    stats["order_items_blank_linetotal_recomputable"] = 40

    # --- Payments ---
    inject_nulls(raw["Payments"], "transaction_ref", 0.020, "payments_null_txn_ref")
    inject_case_ws(raw["Payments"], "payment_method", 0.018, "payments_case_ws_method")

    # --- Returns ---
    inject_nulls(raw["Returns"], "customer_comment", 0.045, "returns_null_comment")
    inject_nulls(raw["Returns"], "item_condition", 0.020, "returns_null_condition")

    # --- Marketing ---
    inject_nulls(raw["Marketing"], "impressions", 0.025, "marketing_null_impressions")

    # --- Inventory ---
    inject_nulls(raw["Inventory"], "last_restock_date", 0.020, "inventory_null_last_restock")

    # --- Exact Duplicate Rows ---
    raw["Customers"] = add_duplicates(raw["Customers"], 60, "customers_duplicates")
    raw["Products"] = add_duplicates(raw["Products"], 8, "products_duplicates")
    raw["Orders"] = add_duplicates(raw["Orders"], 120, "orders_duplicates")
    raw["Order_Items"] = add_duplicates(raw["Order_Items"], 150, "order_items_duplicates")
    raw["Payments"] = add_duplicates(raw["Payments"], 80, "payments_duplicates")
    raw["Returns"] = add_duplicates(raw["Returns"], 30, "returns_duplicates")
    raw["Marketing"] = add_duplicates(raw["Marketing"], 6, "marketing_duplicates")
    raw["Inventory"] = add_duplicates(raw["Inventory"], 15, "inventory_duplicates")

    return raw, stats


# ---------------------------------------------------------------------------
# DATA DICTIONARY METADATA
# ---------------------------------------------------------------------------
def build_data_dictionary(tables_clean: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    meta = {
        "Countries": [
            ("country_code", "CHAR(2)", "PK", "No", "ISO 3166-1 alpha-2 country code"),
            ("country_name", "VARCHAR(60)", "None", "No", "Full English country name"),
            ("region", "VARCHAR(30)", "None", "No", "Broad geographic region (North America, Europe, Asia-Pacific, etc.)"),
            ("sub_region", "VARCHAR(40)", "None", "No", "Geographic sub-region"),
            ("currency_code", "CHAR(3)", "None", "No", "ISO 4217 local currency code"),
            ("vat_tax_rate", "DECIMAL(5,3)", "None", "No", "Applied sales tax / VAT rate used to calculate order tax"),
            ("shipping_zone", "VARCHAR(10)", "None", "No", "Fulfillment shipping zone tier (Zone 1-4)"),
            ("base_shipping_fee_usd", "DECIMAL(8,2)", "None", "No", "Standard shipping fee in USD below free-shipping threshold"),
            ("avg_delivery_days", "INT", "None", "No", "Average transit time in calendar days"),
            ("primary_warehouse", "VARCHAR(10)", "None", "No", "Default fulfillment center code (WH-NA, WH-EU, WH-APAC)"),
            ("market_tier", "VARCHAR(10)", "None", "No", "Commercial market tier (Tier 1-3)"),
            ("free_shipping_threshold_usd", "DECIMAL(8,2)", "None", "No", "Minimum net subtotal in USD for free standard shipping"),
            ("is_eu_member", "VARCHAR(3)", "None", "No", "European Union membership flag (Yes/No)"),
        ],
        "Customers": [
            ("customer_id", "VARCHAR(12)", "PK", "No", "Unique customer identifier (CUST-00001..CUST-05000)"),
            ("first_name", "VARCHAR(50)", "None", "No", "Synthetic customer first name"),
            ("last_name", "VARCHAR(50)", "None", "No", "Synthetic customer last name"),
            ("full_name", "VARCHAR(100)", "None", "No", "Combined first and last name"),
            ("email", "VARCHAR(120)", "UNIQUE", "Yes (Raw)", "Synthetic email using RFC 2606 @example.* reserved domains"),
            ("phone", "VARCHAR(30)", "None", "Yes (Raw)", "Synthetic international phone number (555 block)"),
            ("gender", "VARCHAR(25)", "None", "Yes (Raw)", "Self-reported gender category"),
            ("date_of_birth", "DATE", "None", "Yes (Raw)", "Synthetic date of birth (ages 18-76)"),
            ("age_group", "VARCHAR(10)", "None", "No", "Demographic age bracket derived from date_of_birth"),
            ("country_code", "CHAR(2)", "FK -> Countries", "No", "Customer primary country"),
            ("city", "VARCHAR(60)", "None", "Yes (Raw)", "Customer city matching country"),
            ("postal_code", "VARCHAR(20)", "None", "Yes (Raw)", "Synthetic country-formatted postal code"),
            ("signup_date", "DATE", "None", "No", "Account creation date (always <= first order_date)"),
            ("acquisition_channel", "VARCHAR(30)", "None", "No", "Marketing channel that acquired the customer"),
            ("customer_segment", "VARCHAR(20)", "None", "No", "RFM-derived behavioral segment (VIP, Regular, At-Risk, New, etc.)"),
            ("loyalty_tier", "VARCHAR(15)", "None", "No", "Spend/frequency loyalty tier (Bronze, Silver, Gold, Platinum)"),
            ("marketing_opt_in", "VARCHAR(3)", "None", "No", "Email/SMS marketing consent flag (Yes/No)"),
            ("is_active", "VARCHAR(3)", "None", "No", "Active account flag based on recent ordering activity"),
        ],
        "Products": [
            ("product_id", "VARCHAR(12)", "PK", "No", "Unique product identifier (PROD-0001..PROD-0500)"),
            ("sku", "VARCHAR(25)", "UNIQUE", "No", "Stock Keeping Unit code (CAT-SUB-####)"),
            ("product_name", "VARCHAR(120)", "None", "No", "Realistic synthetic product title"),
            ("category", "VARCHAR(40)", "None", "No", "Primary merchandising category (8 categories)"),
            ("sub_category", "VARCHAR(40)", "None", "No", "Secondary product sub-category"),
            ("brand", "VARCHAR(40)", "None", "Yes (Raw)", "Fictional brand name"),
            ("unit_cost_usd", "DECIMAL(10,2)", "None", "No", "Wholesale / COGS cost per unit in USD"),
            ("unit_price_usd", "DECIMAL(10,2)", "None", "No", "Standard retail selling price in USD"),
            ("gross_margin_pct", "DECIMAL(5,2)", "None", "No", "(unit_price - unit_cost) / unit_price * 100"),
            ("weight_kg", "DECIMAL(6,2)", "None", "Yes (Raw)", "Packaged shipping weight in kilograms"),
            ("rating_avg", "DECIMAL(3,1)", "None", "Yes (Raw)", "Average customer review score (2.8 - 4.9)"),
            ("review_count", "INT", "None", "No", "Total number of customer reviews"),
            ("launch_date", "DATE", "None", "No", "Product catalog launch date (<= first order_date)"),
            ("is_discontinued", "VARCHAR(3)", "None", "No", "Whether SKU is discontinued (Yes/No)"),
            ("supplier_name", "VARCHAR(80)", "None", "No", "Fictional upstream supplier company name"),
        ],
        "Inventory": [
            ("inventory_id", "VARCHAR(12)", "PK", "No", "Unique inventory snapshot record ID"),
            ("product_id", "VARCHAR(12)", "FK -> Products", "No", "Product identifier"),
            ("warehouse_code", "VARCHAR(10)", "None", "No", "Fulfillment center code (WH-NA, WH-EU, WH-APAC)"),
            ("warehouse_city", "VARCHAR(40)", "None", "No", "City and country of warehouse"),
            ("warehouse_region", "VARCHAR(30)", "None", "No", "Region served by warehouse"),
            ("stock_on_hand", "INT", "None", "No", "Total physical units currently in warehouse"),
            ("stock_reserved", "INT", "None", "No", "Units allocated to open/processing orders"),
            ("stock_available", "INT", "None", "No", "Sellable units (stock_on_hand - stock_reserved)"),
            ("safety_stock", "INT", "None", "No", "Minimum buffer stock threshold"),
            ("reorder_level", "INT", "None", "No", "Trigger level to issue a purchase order"),
            ("reorder_quantity", "INT", "None", "No", "Standard replenishment batch size"),
            ("lead_time_days", "INT", "None", "No", "Supplier replenishment lead time in days"),
            ("unit_cost_usd", "DECIMAL(10,2)", "None", "No", "Unit valuation cost matching Products.unit_cost_usd"),
            ("inventory_value_usd", "DECIMAL(12,2)", "None", "No", "Total stock value (stock_on_hand * unit_cost_usd)"),
            ("last_restock_date", "DATE", "None", "Yes (Raw)", "Date of most recent stock receipt"),
            ("next_restock_date", "DATE", "None", "Yes", "Expected replenishment date (for low/out-of-stock SKUs)"),
            ("stock_status", "VARCHAR(20)", "None", "No", "In Stock, Low Stock, Out of Stock, Overstock, Discontinued"),
            ("snapshot_date", "DATE", "None", "No", "Inventory snapshot as-of date (2025-12-31)"),
        ],
        "Marketing": [
            ("campaign_id", "VARCHAR(12)", "PK", "No", "Unique advertising campaign ID (CMP-0001..CMP-0240)"),
            ("campaign_name", "VARCHAR(120)", "None", "No", "Descriptive campaign name including year, theme, channel"),
            ("channel", "VARCHAR(30)", "None", "No", "Advertising platform/channel"),
            ("target_region", "VARCHAR(30)", "None", "No", "Targeted geographic region"),
            ("target_country_code", "CHAR(2)", "FK -> Countries", "Yes", "Specific target country (NULL for Global campaigns)"),
            ("start_date", "DATE", "None", "No", "Campaign start date"),
            ("end_date", "DATE", "None", "No", "Campaign end date"),
            ("budget_usd", "DECIMAL(12,2)", "None", "No", "Planned campaign budget in USD"),
            ("spend_usd", "DECIMAL(12,2)", "None", "No", "Actual advertising spend in USD"),
            ("impressions", "INT", "None", "Yes (Raw)", "Total ad impressions served"),
            ("clicks", "INT", "None", "No", "Total ad clicks generated"),
            ("conversions", "INT", "None", "No", "Platform-reported conversions"),
            ("attributed_revenue_usd", "DECIMAL(12,2)", "None", "No", "Marketing-attributed revenue in USD"),
            ("ctr_pct", "DECIMAL(5,2)", "None", "No", "Click-Through Rate = clicks / impressions * 100"),
            ("cpc_usd", "DECIMAL(8,2)", "None", "No", "Cost Per Click = spend_usd / clicks"),
            ("cpa_usd", "DECIMAL(8,2)", "None", "No", "Cost Per Acquisition = spend_usd / conversions"),
            ("roas", "DECIMAL(6,2)", "None", "No", "Return on Ad Spend = attributed_revenue_usd / spend_usd"),
            ("campaign_status", "VARCHAR(15)", "None", "No", "Completed or Active"),
        ],
        "Orders": [
            ("order_id", "VARCHAR(12)", "PK", "No", "Unique order header ID (ORD-000001..ORD-020000)"),
            ("customer_id", "VARCHAR(12)", "FK -> Customers", "No", "Purchasing customer ID"),
            ("order_date", "DATE", "None", "No", "Order placement date (2024-01-01 to 2025-12-31)"),
            ("order_timestamp", "DATETIME", "None", "No", "Exact synthetic order placement timestamp"),
            ("ship_date", "DATE", "None", "Yes", "Shipment dispatch date (NULL if Cancelled/Processing)"),
            ("delivery_date", "DATE", "None", "Yes", "Delivery date (NULL if Cancelled/Processing/Shipped)"),
            ("country_code", "CHAR(2)", "FK -> Countries", "No", "Shipping destination country"),
            ("shipping_city", "VARCHAR(60)", "None", "Yes (Raw)", "Shipping destination city"),
            ("sales_channel", "VARCHAR(25)", "None", "Yes (Raw)", "Ordering platform (Web Desktop, Mobile Web, iOS, Android, Marketplace)"),
            ("campaign_id", "VARCHAR(12)", "FK -> Marketing", "Yes", "Attributed marketing campaign (NULL = organic/direct)"),
            ("promo_code", "VARCHAR(20)", "None", "Yes", "Applied promotional discount code"),
            ("order_status", "VARCHAR(25)", "None", "No", "Delivered, Shipped, Processing, Cancelled, Returned, Partially Returned"),
            ("cancellation_reason", "VARCHAR(40)", "None", "Yes", "Reason populated only when order_status = Cancelled"),
            ("item_count", "INT", "None", "No", "Total units ordered = SUM(Order_Items.quantity)"),
            ("gross_subtotal_usd", "DECIMAL(12,2)", "None", "No", "Pre-discount merchandise total = SUM(gross_line_amount_usd)"),
            ("discount_amount_usd", "DECIMAL(12,2)", "None", "No", "Total line discounts = SUM(Order_Items.discount_amount_usd)"),
            ("net_subtotal_usd", "DECIMAL(12,2)", "None", "No", "Post-discount merchandise subtotal = gross_subtotal - discount"),
            ("shipping_fee_usd", "DECIMAL(8,2)", "None", "No", "Shipping charge (0 when above free threshold or FREESHIP)"),
            ("tax_amount_usd", "DECIMAL(10,2)", "None", "No", "VAT/sales tax = ROUND(net_subtotal * vat_tax_rate, 2)"),
            ("order_total_usd", "DECIMAL(12,2)", "None", "Yes (Raw)", "Grand total billed = net_subtotal + shipping + tax"),
            ("cogs_total_usd", "DECIMAL(12,2)", "None", "No", "Total cost of goods sold = SUM(Order_Items.line_cost_usd)"),
            ("gross_profit_usd", "DECIMAL(12,2)", "None", "No", "Merchandise gross profit = net_subtotal - cogs_total"),
            ("warehouse_code", "VARCHAR(10)", "None", "No", "Fulfillment warehouse fulfilling this order"),
        ],
        "Order_Items": [
            ("order_item_id", "VARCHAR(12)", "PK", "No", "Unique line-item ID (OI-0000001..OI-005xxxx)"),
            ("order_id", "VARCHAR(12)", "FK -> Orders", "No", "Parent order ID"),
            ("product_id", "VARCHAR(12)", "FK -> Products", "No", "Purchased product ID"),
            ("quantity", "INT", "None", "No", "Units ordered for this line item (1-4)"),
            ("unit_price_usd", "DECIMAL(10,2)", "None", "No", "Unit selling price matching Products.unit_price_usd"),
            ("unit_cost_usd", "DECIMAL(10,2)", "None", "No", "Unit cost matching Products.unit_cost_usd"),
            ("discount_pct", "DECIMAL(4,2)", "None", "No", "Applied discount fraction (0.00 to 0.20)"),
            ("gross_line_amount_usd", "DECIMAL(12,2)", "None", "No", "quantity * unit_price_usd"),
            ("discount_amount_usd", "DECIMAL(12,2)", "None", "No", "ROUND(gross_line_amount_usd * discount_pct, 2)"),
            ("line_total_usd", "DECIMAL(12,2)", "None", "Yes (Raw)", "Net line revenue = gross_line_amount - discount_amount"),
            ("line_cost_usd", "DECIMAL(12,2)", "None", "No", "Line COGS = quantity * unit_cost_usd"),
            ("line_profit_usd", "DECIMAL(12,2)", "None", "No", "Line gross profit = line_total - line_cost"),
            ("is_returned", "VARCHAR(3)", "None", "No", "Yes if item appears in Returns table, else No"),
        ],
        "Payments": [
            ("payment_id", "VARCHAR(12)", "PK", "No", "Unique payment transaction ID (PAY-000001..PAY-020000)"),
            ("order_id", "VARCHAR(12)", "FK -> Orders", "No", "1:1 reference to Orders.order_id"),
            ("customer_id", "VARCHAR(12)", "FK -> Customers", "No", "Customer ID"),
            ("payment_date", "DATE", "None", "No", "Payment authorization/settlement date"),
            ("payment_method", "VARCHAR(35)", "None", "No", "Visa, Mastercard, PayPal, Apple Pay, Google Pay, Debit, Klarna, Bank"),
            ("card_brand", "VARCHAR(20)", "None", "Yes", "Card network brand (NULL for non-card methods)"),
            ("payment_status", "VARCHAR(25)", "None", "No", "Paid, Partially Refunded, Refunded, Voided"),
            ("currency_code", "CHAR(3)", "None", "No", "Customer local currency code (amounts normalized in USD)"),
            ("order_total_usd", "DECIMAL(12,2)", "None", "No", "Order total matching Orders.order_total_usd"),
            ("amount_charged_usd", "DECIMAL(12,2)", "None", "No", "Captured payment (0.00 if Voided, else order_total_usd)"),
            ("refund_amount_usd", "DECIMAL(12,2)", "None", "No", "Total refunded amount in USD"),
            ("net_collected_usd", "DECIMAL(12,2)", "None", "No", "amount_charged_usd - refund_amount_usd"),
            ("processing_fee_usd", "DECIMAL(10,2)", "None", "No", "Gateway processing fee in USD"),
            ("installments", "INT", "None", "No", "Number of payment installments (4 for Klarna BNPL, else 1)"),
            ("transaction_ref", "VARCHAR(25)", "UNIQUE", "Yes (Raw)", "Synthetic payment gateway reference code"),
        ],
        "Returns": [
            ("return_id", "VARCHAR(12)", "PK", "No", "Unique return authorization ID"),
            ("order_id", "VARCHAR(12)", "FK -> Orders", "No", "Parent order ID"),
            ("order_item_id", "VARCHAR(12)", "FK -> Order_Items", "No", "Returned line item ID (unique in Cleaned)"),
            ("customer_id", "VARCHAR(12)", "FK -> Customers", "No", "Customer requesting return"),
            ("product_id", "VARCHAR(12)", "FK -> Products", "No", "Returned product ID"),
            ("return_request_date", "DATE", "None", "No", "Date customer initiated return"),
            ("return_completed_date", "DATE", "None", "Yes", "Date return processed/refunded (NULL if still In Transit/Approved)"),
            ("quantity_returned", "INT", "None", "No", "Units returned for this line item"),
            ("return_reason", "VARCHAR(40)", "None", "No", "Categorized return reason"),
            ("item_condition", "VARCHAR(25)", "None", "Yes (Raw)", "Inspection condition (Unopened/New, Opened - Like New, Used, Damaged)"),
            ("restockable", "VARCHAR(3)", "None", "No", "Whether item can return to sellable inventory (Yes/No)"),
            ("return_status", "VARCHAR(15)", "None", "No", "Completed, Approved, or In Transit"),
            ("refund_subtotal_usd", "DECIMAL(12,2)", "None", "No", "Returned merchandise net subtotal in USD"),
            ("refund_tax_usd", "DECIMAL(10,2)", "None", "No", "Refunded VAT/sales tax in USD"),
            ("refund_amount_usd", "DECIMAL(12,2)", "None", "No", "Total refund = refund_subtotal_usd + refund_tax_usd"),
            ("refund_method", "VARCHAR(30)", "None", "No", "Original Payment Method or Store Credit"),
            ("customer_comment", "VARCHAR(255)", "None", "Yes (Raw)", "Synthetic free-text feedback ideal for LLM sentiment/topic analysis"),
        ],
    }

    rows = []
    for table_name, cols in meta.items():
        df = tables_clean[table_name]
        for col_name, dtype, key, nullable, desc in cols:
            sample = ""
            if col_name in df.columns:
                non_null = df[col_name].dropna()
                if len(non_null) > 0:
                    sample = str(non_null.iloc[0])
            rows.append({
                "table_name": table_name,
                "column_name": col_name,
                "data_type": dtype,
                "key_constraint": key,
                "nullable": nullable,
                "example_value": sample,
                "description": desc,
                "is_synthetic_note": "Synthetic - GlobalShop Online",
            })
    return pd.DataFrame(rows)


def save_csvs(tables: Dict[str, pd.DataFrame], dd_df: pd.DataFrame, out_dir: Path) -> None:
    file_map = {
        "Countries": "countries.csv",
        "Customers": "customers.csv",
        "Products": "products.csv",
        "Inventory": "inventory.csv",
        "Marketing": "marketing.csv",
        "Orders": "orders.csv",
        "Order_Items": "order_items.csv",
        "Payments": "payments.csv",
        "Returns": "returns.csv",
    }
    for name, fname in file_map.items():
        tables[name].to_csv(out_dir / fname, index=False, encoding="utf-8")
    dd_df.to_csv(out_dir / "data_dictionary.csv", index=False, encoding="utf-8")


def main() -> None:
    ensure_dirs()
    rng = np.random.default_rng(SEED)

    print("[1/6] Building Countries...")
    countries_df, cities = build_countries()

    print("[2/6] Building Customers (5,000 records)...")
    customers_df = build_customers(rng, countries_df, cities, n=5000)

    print("[3/6] Building Products (500 records)...")
    products_df, return_probs_map = build_products(rng)

    print("[4/6] Building Inventory (1,500 warehouse-SKU records)...")
    inventory_df = build_inventory(rng, products_df)

    print("[5/6] Building Marketing (240 campaign records)...")
    marketing_df = build_marketing(rng)

    print("[6/6] Building Orders (20,000), Order_Items (~50,000+), Payments (20,000), Returns...")
    customers_df, orders_df, order_items_df, payments_df, returns_df = build_transactions(
        rng, countries_df, customers_df, products_df, marketing_df, return_probs_map, n_orders=20000
    )

    clean_tables = {
        "Customers": customers_df,
        "Products": products_df,
        "Orders": orders_df,
        "Order_Items": order_items_df,
        "Payments": payments_df,
        "Returns": returns_df,
        "Marketing": marketing_df,
        "Inventory": inventory_df,
        "Countries": countries_df,
    }

    print("\n--- Clean Table Row Counts ---")
    for k, v in clean_tables.items():
        print(f"  {k:12s}: {len(v):,} rows x {len(v.columns)} cols")

    print("\nInjecting realistic data-quality issues to build RAW dataset...")
    raw_tables, injected_stats = inject_raw_issues(clean_tables, rng)

    print("\n--- Raw Table Row Counts ---")
    for k, v in raw_tables.items():
        print(f"  {k:12s}: {len(v):,} rows")

    dd_df = build_data_dictionary(clean_tables)

    # Save cleaned CSVs (source-of-truth for reference) and raw CSVs
    save_csvs(clean_tables, dd_df, CLEAN_CSV_DIR)
    save_csvs(raw_tables, dd_df, RAW_CSV_DIR)

    # Persist injected stats & schema metadata JSON for downstream scripts & LLM integration
    meta_out = {
        "dataset_name": "GlobalShop Online Synthetic E-Commerce Dataset",
        "is_synthetic": True,
        "disclaimer": (
            "100% synthetic dataset created for portfolio, educational, analytics, SQL, "
            "Python, Excel 365, Power BI, and LLM integration purposes. "
            "No real customer or company data is included."
        ),
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "date_range": {"start": "2024-01-01", "end": "2025-12-31"},
        "currency": "USD",
        "random_seed": SEED,
        "raw_row_counts": {k: int(len(v)) for k, v in raw_tables.items()},
        "clean_row_counts": {k: int(len(v)) for k, v in clean_tables.items()},
        "injected_raw_issues": injected_stats,
        "tables": {},
    }
    for tbl in clean_tables:
        t_dd = dd_df[dd_df["table_name"] == tbl]
        meta_out["tables"][tbl] = {
            "row_count_clean": int(len(clean_tables[tbl])),
            "row_count_raw": int(len(raw_tables[tbl])),
            "columns": [
                {
                    "name": r["column_name"],
                    "data_type": r["data_type"],
                    "key": r["key_constraint"],
                    "nullable": r["nullable"],
                    "example": r["example_value"],
                    "description": r["description"],
                }
                for _, r in t_dd.iterrows()
            ],
        }
    (SQL_DIR / "data_dictionary.json").write_text(json.dumps(meta_out, indent=2), encoding="utf-8")

    print("\nSaved raw CSVs to:", RAW_CSV_DIR)
    print("Saved cleaned CSVs to:", CLEAN_CSV_DIR)
    print("Saved LLM/schema metadata to:", SQL_DIR / "data_dictionary.json")


if __name__ == "__main__":
    main()
