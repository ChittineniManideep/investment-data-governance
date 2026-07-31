"""
Golden source reconciliation: compares Bloomberg-style, Refinitiv-style, and
internal system feeds against each other, flags breaks by type, and writes
an exception report — the core deliverable a "monitor pipelines, escalate
per SLA" data feed role actually does day to day.

Break types detected:
  - PRICE_BREAK        : two sources disagree beyond tolerance for the same date
  - STALE_PRICE        : a source repeats the prior day's price unchanged
  - MISSING_FEED        : a source has no row for a security/date the others have
  - IDENTIFIER_MISMATCH : ISIN on a feed row doesn't match the security master
"""
import pandas as pd

PRICE_TOLERANCE_PCT = 0.01  # 1% — breaks beyond this are flagged for investigation

DATA_DIR = "../data"

sec_master = pd.read_csv(f"{DATA_DIR}/security_master.csv")
bbg = pd.read_csv(f"{DATA_DIR}/feed_bloomberg_style.csv")
ref = pd.read_csv(f"{DATA_DIR}/feed_refinitiv_style.csv")
internal = pd.read_csv(f"{DATA_DIR}/feed_internal.csv")

exceptions = []


def log_exception(security_id, trade_date, break_type, detail, severity):
    exceptions.append({
        "security_id": security_id,
        "trade_date": trade_date,
        "break_type": break_type,
        "detail": detail,
        "severity": severity,
    })


# ---------------------------------------------------------------------
# 1. Identifier mismatch — feed ISIN vs. security master ISIN
# ---------------------------------------------------------------------
master_isin = sec_master.set_index("security_id")["isin"].to_dict()
for name, feed in [("Bloomberg", bbg), ("Refinitiv", ref), ("Internal", internal)]:
    merged = feed.merge(sec_master[["security_id", "isin"]], on="security_id",
                         suffixes=("_feed", "_master"))
    mismatches = merged[merged["isin_feed"] != merged["isin_master"]]
    for _, row in mismatches.iterrows():
        log_exception(row["security_id"], row["trade_date"], "IDENTIFIER_MISMATCH",
                       f"{name} feed ISIN '{row['isin_feed']}' != security master "
                       f"'{row['isin_master']}'", "HIGH")

# ---------------------------------------------------------------------
# 2. Stale price — a source repeats the prior day's price for 2+ consecutive days
# ---------------------------------------------------------------------
for name, feed in [("Bloomberg", bbg), ("Refinitiv", ref), ("Internal", internal)]:
    f = feed.sort_values(["security_id", "trade_date"]).copy()
    f["prev_price"] = f.groupby("security_id")["price"].shift(1)
    stale = f[(f["price"] == f["prev_price"])]
    for _, row in stale.iterrows():
        log_exception(row["security_id"], row["trade_date"], "STALE_PRICE",
                       f"{name} price unchanged from prior day ({row['price']})", "MEDIUM")

# ---------------------------------------------------------------------
# 3. Missing feed — a security/date present in Bloomberg but absent elsewhere
# ---------------------------------------------------------------------
bbg_keys = set(zip(bbg["security_id"], bbg["trade_date"]))
ref_keys = set(zip(ref["security_id"], ref["trade_date"]))
int_keys = set(zip(internal["security_id"], internal["trade_date"]))

for sid, dt in bbg_keys - ref_keys:
    log_exception(sid, dt, "MISSING_FEED", "Present in Bloomberg, missing from Refinitiv", "MEDIUM")
for sid, dt in bbg_keys - int_keys:
    log_exception(sid, dt, "MISSING_FEED", "Present in Bloomberg, missing from Internal", "HIGH")

# ---------------------------------------------------------------------
# 4. Price break — sources disagree beyond tolerance for the same security/date
# ---------------------------------------------------------------------
merged = bbg.merge(ref, on=["security_id", "trade_date"], suffixes=("_bbg", "_ref"))
merged = merged.merge(internal, on=["security_id", "trade_date"])
merged = merged.rename(columns={"price": "price_internal"})

merged["pct_diff_bbg_ref"] = (merged["price_bbg"] - merged["price_ref"]).abs() / merged["price_bbg"]
merged["pct_diff_bbg_int"] = (merged["price_bbg"] - merged["price_internal"]).abs() / merged["price_bbg"]

breaks_bbg_ref = merged[merged["pct_diff_bbg_ref"] > PRICE_TOLERANCE_PCT]
for _, row in breaks_bbg_ref.iterrows():
    log_exception(row["security_id"], row["trade_date"], "PRICE_BREAK",
                   f"Bloomberg {row['price_bbg']} vs Refinitiv {row['price_ref']} "
                   f"({row['pct_diff_bbg_ref']:.2%} diff)", "HIGH")

breaks_bbg_int = merged[merged["pct_diff_bbg_int"] > PRICE_TOLERANCE_PCT]
for _, row in breaks_bbg_int.iterrows():
    log_exception(row["security_id"], row["trade_date"], "PRICE_BREAK",
                   f"Bloomberg {row['price_bbg']} vs Internal {row['price_internal']} "
                   f"({row['pct_diff_bbg_int']:.2%} diff)", "CRITICAL")

# ---------------------------------------------------------------------
# Write exception report
# ---------------------------------------------------------------------
exc_df = pd.DataFrame(exceptions).sort_values(["severity", "trade_date"],
    key=lambda s: s.map({"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}) if s.name == "severity" else s)
exc_df.to_csv(f"{DATA_DIR}/exception_report.csv", index=False)

print(f"Reconciliation complete. {len(exc_df)} exceptions logged to exception_report.csv")
print(exc_df["break_type"].value_counts().to_string())
print("\nSeverity breakdown:")
print(exc_df["severity"].value_counts().to_string())
