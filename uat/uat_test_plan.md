# UAT Test Plan — New Vendor Feed Onboarding

**Scope:** Onboarding a new investment data feed (e.g. a third pricing vendor) into the
reconciliation pipeline, following the DQ rule catalog in `../dq_rules/`.

## Test approach

Test cases are split the same way the DQ catalog is: static-data checks (run once at
onboarding) and dynamic-data checks (run against a sample of live feed data before
go-live sign-off).

## Test cases — Static data onboarding

| ID | Test case | Steps | Expected result | DQ rule ref |
|---|---|---|---|---|
| UAT-01 | New feed's identifier scheme maps correctly to `security_master` | Load a sample of the new feed, join on ISIN/SEDOL/CUSIP against `security_master` | 100% of sample rows resolve to a known `security_id`; unmatched rows are flagged, not silently dropped | DQ-010 |
| UAT-02 | New feed's currency codes are valid | Load sample, check `currency` field against ISO 4217 reference | No invalid/unmapped currency codes | DQ-004 |
| UAT-03 | New feed's asset class taxonomy maps to internal taxonomy | Compare feed's asset class labels to internal `asset_class` domain values | A documented mapping table exists for every distinct feed value; no unmapped values | — (new mapping requirement) |
| UAT-04 | Feed delivery file naming/schema matches the agreed vendor spec | Compare a live sample file's column headers and file naming convention to the vendor onboarding spec | Exact match; any drift is rejected before the file reaches the pipeline | — |

## Test cases — Dynamic data / pipeline behaviour

| ID | Test case | Steps | Expected result | DQ rule ref |
|---|---|---|---|---|
| UAT-05 | Feed arrives within SLA window | Monitor 5 consecutive business days of test delivery | 100% on-time arrival, or a logged and explainable exception for each miss | DQ-007 |
| UAT-06 | Reconciliation correctly flags a seeded price break | Manually inject a >1% price discrepancy into a test row, run `reconciliation.py` | The injected break appears in `exception_report.csv` with `PRICE_BREAK` and `CRITICAL`/`HIGH` severity as appropriate | DQ-008 |
| UAT-07 | Reconciliation correctly flags a seeded stale price | Manually inject an unchanged price for 2 consecutive days into a test row | The injected stale price appears in `exception_report.csv` with `STALE_PRICE` | DQ-009 |
| UAT-08 | Reconciliation correctly flags a missing feed day | Remove a test row entirely for one security/date | `MISSING_FEED` exception logged for the correct security/date | DQ-007 |
| UAT-09 | Exception severity and SLA routing is correct | Cross-check a sample of logged exceptions against `../sla_monitoring/sla_escalation_matrix.md` | Each exception's severity routes to the correct response SLA and owner | — |
| UAT-10 | No false positives on clean data | Run reconciliation against a known-clean sample (no seeded breaks) | Zero exceptions logged | — |

## Sign-off

| Role | Responsibility | Sign-off required before |
|---|---|---|
| Data Operations Analyst | Executes UAT-01 to UAT-10, documents results | Feed moves from test to production schedule |
| Data Governance Lead | Reviews DQ rule coverage is complete for the new feed | Feed added to the official DQ rule catalog |
| Business stakeholder (Trading/Valuation) | Confirms the new feed meets their downstream use case | Feed used in live valuation/reporting |

## Defect log template

| Defect ID | Test case | Description | Severity | Status | Owner |
|---|---|---|---|---|---|
| _(example)_ D-001 | UAT-06 | Reconciliation script does not flag a break below 1.5% even though tolerance is set to 1% | High | Open | Data Operations |
