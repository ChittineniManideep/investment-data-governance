# Data Quality Rule Catalog — Investment Reference & Market Data

Extends the DQ rule discipline from the Manufacturing Data Governance Framework
project to investment-specific static and dynamic data attributes (securities,
funds, pricing feeds).

## Dimension definitions used throughout

| Dimension | Definition |
|---|---|
| Completeness | Required attribute is populated |
| Accuracy | Value is correct — verified against a trusted source or tolerance band |
| Timeliness | Data arrives within the expected SLA window |
| Consistency | Same entity's attribute agrees across sources/systems |
| Uniqueness | No duplicate records for the same entity/date |
| Validity | Value conforms to expected format/domain (e.g. ISIN checksum) |

## Rule catalog

| Rule ID | Attribute | Dimension | Rule logic | Severity | Where implemented |
|---|---|---|---|---|---|
| DQ-001 | `isin` | Validity | Must be 12 characters, 2-letter country prefix, valid Luhn-style checksum digit | Critical | `dq_checks.sql` #1 |
| DQ-002 | `isin` | Uniqueness | No two securities in `security_master` share an ISIN | Critical | `dq_checks.sql` #2 |
| DQ-003 | `security_name` | Completeness | Never null/blank | High | `dq_checks.sql` #3 |
| DQ-004 | `base_currency` | Validity | Must be a valid ISO 4217 code from the reference list | High | `dq_checks.sql` #4 |
| DQ-005 | `maturity_date` (bonds) | Consistency | Must be populated for `asset_class` containing "Bond", null otherwise | Medium | `dq_checks.sql` #5 |
| DQ-006 | `coupon_rate` (bonds) | Validity | Must be between 0% and 25% where populated | Medium | `dq_checks.sql` #6 |
| DQ-007 | `price` (daily feed) | Timeliness | A price must exist for every active security for every trading date, per source | High | `reconciliation.py` MISSING_FEED |
| DQ-008 | `price` (daily feed) | Accuracy | Cross-source price variance must be ≤ 1% (configurable tolerance) | Critical | `reconciliation.py` PRICE_BREAK |
| DQ-009 | `price` (daily feed) | Consistency | Price must not be identical to prior trading day for 2+ consecutive days (stale detection) | Medium | `reconciliation.py` STALE_PRICE |
| DQ-010 | `isin` (feed row) | Consistency | Feed-level ISIN must match `security_master.isin` for the same `security_id` | Critical | `reconciliation.py` IDENTIFIER_MISMATCH |
| DQ-011 | `fund_isin` | Uniqueness | No two share classes in `fund_static` share a fund ISIN | Critical | `dq_checks.sql` #7 |
| DQ-012 | `nav_frequency` | Validity | Must be one of the approved domain values (`Daily`, `Weekly`, `Monthly`) | Low | `dq_checks.sql` #8 |
| DQ-013 | `listing_status` | Consistency | A security flagged `suspended` should have no new price rows after the suspension date | High | `dq_checks.sql` #9 |

## Severity → response SLA (feeds into `../sla_monitoring/sla_escalation_matrix.md`)

| Severity | Definition | Response SLA |
|---|---|---|
| Critical | Blocks downstream NAV/valuation processes | Investigate within 1 hour, escalate if unresolved in 4 hours |
| High | Data unreliable for reporting but not valuation-blocking | Investigate same business day |
| Medium | Minor inconsistency, low downstream impact | Investigate within 2 business days |
| Low | Cosmetic / informational | Batch review weekly |

## Design note

Rules DQ-001 through DQ-006 and DQ-011/012/013 are **static-data rules** — checked
once when a record is created or amended. Rules DQ-007 through DQ-010 are
**dynamic-data rules** — checked every time a new feed lands, which is why they're
implemented as part of the reconciliation pipeline rather than a one-off SQL check.
This split mirrors how a real investment data operations team separates security
master governance from daily feed monitoring.
