"""
Generates:
  1. security_master.csv       — golden source static reference data
  2. fund_static.csv           — fund/share-class static data
  3. feed_bloomberg_style.csv  — vendor feed A, daily dynamic attributes
  4. feed_refinitiv_style.csv  — vendor feed B, daily dynamic attributes
  5. feed_internal.csv         — internal system of record, daily dynamic attributes

Feeds are deliberately seeded with discrepancies (price breaks, stale prices,
missing fields, identifier mismatches) so reconciliation.py has real breaks to find —
this isn't a "clean data" toy example.
"""
import csv
import random
from datetime import datetime, timedelta

random.seed(7)
OUT = "../data"

ASSET_CLASSES = ["Equity", "Government Bond", "Corporate Bond", "ETF", "Money Market"]
CURRENCIES = ["EUR", "USD", "GBP", "CHF", "JPY"]
COUNTRIES = ["IE", "US", "GB", "DE", "FR", "LU"]
ISSUERS = ["Ardan Holdings", "Meridian Corp", "Northgate plc", "Solaris Group",
           "Fenwick Industries", "Castleview Ltd", "Ballymore Capital", "Trident Utilities"]

N_SECURITIES = 120
N_FUNDS = 25
DAYS = 20  # trading days of feed history
start_date = datetime(2026, 6, 1)


def gen_isin(i):
    return f"IE00{i:06d}"


def gen_sedol(i):
    return f"B{i:06d}"


def gen_cusip(i):
    return f"{i:09d}"[:9]


# ---------------------------------------------------------------------
# 1. security_master.csv — the golden source
# ---------------------------------------------------------------------
securities = []
for i in range(1, N_SECURITIES + 1):
    asset_class = random.choice(ASSET_CLASSES)
    securities.append({
        "security_id": i,
        "isin": gen_isin(i),
        "sedol": gen_sedol(i),
        "cusip": gen_cusip(i),
        "bloomberg_ticker": f"SEC{i} {random.choice(['LN','GY','US','ID'])} Equity",
        "security_name": f"{random.choice(ISSUERS)} {asset_class} {i}",
        "asset_class": asset_class,
        "issuer_country": random.choice(COUNTRIES),
        "base_currency": random.choice(CURRENCIES),
        "coupon_rate": round(random.uniform(1.0, 6.5), 3) if "Bond" in asset_class else "",
        "maturity_date": (start_date + timedelta(days=random.randint(365, 3650))).date().isoformat()
                          if "Bond" in asset_class else "",
        "listing_status": random.choices(["active", "suspended"], weights=[97, 3])[0],
    })

with open(f"{OUT}/security_master.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=securities[0].keys())
    w.writeheader()
    w.writerows(securities)

# ---------------------------------------------------------------------
# 2. fund_static.csv
# ---------------------------------------------------------------------
funds = []
for i in range(1, N_FUNDS + 1):
    funds.append({
        "fund_id": i,
        "fund_isin": gen_isin(1000 + i),
        "fund_name": f"{random.choice(ISSUERS)} {random.choice(['Growth','Income','Balanced','Global Equity','Bond'])} Fund",
        "share_class": random.choice(["A Acc", "A Inc", "I Acc", "R Acc"]),
        "base_currency": random.choice(CURRENCIES),
        "nav_frequency": random.choice(["Daily", "Weekly"]),
        "launch_date": (start_date - timedelta(days=random.randint(180, 3000))).date().isoformat(),
        "domicile": random.choice(["IE", "LU"]),
    })

with open(f"{OUT}/fund_static.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=funds[0].keys())
    w.writeheader()
    w.writerows(funds)

# ---------------------------------------------------------------------
# 3–5. Daily feeds from three sources, with deliberate discrepancies
# ---------------------------------------------------------------------
def base_price_series(n_days, start_price):
    prices = [start_price]
    for _ in range(n_days - 1):
        prices.append(round(prices[-1] * (1 + random.uniform(-0.02, 0.02)), 4))
    return prices


bloomberg_rows, refinitiv_rows, internal_rows = [], [], []

for sec in securities:
    sid = sec["security_id"]
    start_price = round(random.uniform(5, 500), 2)
    true_prices = base_price_series(DAYS, start_price)

    for d in range(DAYS):
        trade_date = (start_date + timedelta(days=d)).date().isoformat()
        true_px = true_prices[d]

        # Bloomberg-style feed — occasionally stale (repeats prior day's price)
        bbg_px = true_px
        if random.random() < 0.05 and d > 0:
            bbg_px = true_prices[d - 1]  # stale price break
        bloomberg_rows.append({
            "security_id": sid, "isin": sec["isin"], "trade_date": trade_date,
            "source": "Bloomberg", "price": bbg_px, "currency": sec["base_currency"],
        })

        # Refinitiv-style feed — occasionally a genuine price discrepancy
        # (different data vendor, minor timing/methodology difference)
        ref_px = true_px
        if random.random() < 0.04:
            ref_px = round(true_px * (1 + random.uniform(0.005, 0.03) * random.choice([1, -1])), 4)
        # occasionally missing entirely (vendor didn't publish that day)
        if random.random() < 0.02:
            continue
        refinitiv_rows.append({
            "security_id": sid, "isin": sec["isin"], "trade_date": trade_date,
            "source": "Refinitiv", "price": ref_px, "currency": sec["base_currency"],
        })

        # Internal system of record — mostly mirrors Bloomberg (primary vendor)
        # with occasional identifier data-entry error (wrong ISIN suffix digit)
        internal_isin = sec["isin"]
        if random.random() < 0.015:
            internal_isin = internal_isin[:-1] + str((int(internal_isin[-1]) + 1) % 10)
        internal_rows.append({
            "security_id": sid, "isin": internal_isin, "trade_date": trade_date,
            "source": "Internal", "price": true_px, "currency": sec["base_currency"],
        })

for name, rows in [("feed_bloomberg_style.csv", bloomberg_rows),
                    ("feed_refinitiv_style.csv", refinitiv_rows),
                    ("feed_internal.csv", internal_rows)]:
    with open(f"{OUT}/{name}", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

print(f"Generated {len(securities)} securities, {len(funds)} funds, "
      f"{len(bloomberg_rows)} Bloomberg rows, {len(refinitiv_rows)} Refinitiv rows, "
      f"{len(internal_rows)} internal rows over {DAYS} days.")
