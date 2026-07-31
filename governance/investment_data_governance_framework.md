# Investment Data Governance Framework

Extends the Manufacturing Data Governance Framework approach (CDE register, RACI,
DQ scorecard) to investment reference and market data — same governance discipline,
new domain.

## 1. Critical Data Element (CDE) register

| CDE | Entity | Why critical | Owning system |
|---|---|---|---|
| ISIN | Security | Primary identifier for trading, settlement, valuation | Security Master |
| Base Currency | Security / Fund | Drives FX conversion in every downstream valuation | Security Master / Fund Static |
| Price | Security (daily) | Direct NAV/valuation input | Vendor feeds → Internal system |
| Asset Class | Security | Drives risk categorisation and regulatory reporting | Security Master |
| Fund ISIN / Share Class | Fund | Primary identifier for fund-level reporting | Fund Static |
| NAV Frequency | Fund | Governs valuation/reporting cadence | Fund Static |
| Listing Status | Security | Governs whether new prices should be expected | Security Master |
| Maturity Date | Bond | Drives duration/risk calculations | Security Master |

## 2. RACI — Data Quality & Exception Management

| Activity | Data Operations Analyst | Data Governance Lead | Internal Systems Team | Vendor Relationship Owner | Business Stakeholder |
|---|---|---|---|---|---|
| Daily reconciliation run & exception triage | R/A | I | I | I | I |
| Investigate CRITICAL/HIGH exceptions | R | A | C | C | I |
| Escalate persistent vendor data issues | R | A | I | R | I |
| Approve new DQ rule additions to catalog | C | A/R | I | I | C |
| Sign off new feed onboarding (UAT) | R | A | C | C | R |
| Quarterly DQ scorecard review | R | A | I | I | I |
| Amend CDE register | C | A/R | I | I | C |

*R = Responsible, A = Accountable, C = Consulted, I = Informed*

## 3. DQ Scorecard — structure

A monthly scorecard tracking, per CDE, the same dimensions as the rule catalog:

| CDE | Completeness % | Accuracy % (within tolerance) | Timeliness % (on-SLA) | Open Critical Exceptions | Trend vs. prior month |
|---|---|---|---|---|---|
| ISIN | — | — | — | — | — |
| Price | — | — | — | — | — |
| Base Currency | — | — | — | — | — |
| ... | | | | | |

Populated from `reconciliation.py` output aggregated monthly; the exception report's
`break_type` and `severity` columns map directly to the scorecard's Accuracy and Open
Critical Exceptions columns.

## 4. Escalation principle

Every exception has a named accountable owner (per the RACI above) and a response SLA
(see `../sla_monitoring/sla_escalation_matrix.md`) — no exception sits unowned. This
mirrors the control discipline of the Manufacturing DG Framework: governance isn't a
report that gets read once a quarter, it's a live operational loop between the DQ rule
catalog, the reconciliation pipeline, and named owners.

## 5. Change control

Any change to the CDE register, DQ rule catalog, or tolerance thresholds (e.g. the 1%
price variance tolerance in `dq_checks.sql`) requires Data Governance Lead sign-off and
is version-logged — consistent with treating these as controlled reference data, not
ad hoc script parameters.
