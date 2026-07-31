# SLA & Escalation Matrix — Data Feed Monitoring

## Feed delivery SLA

| Feed | Expected arrival | Monitoring check | Missed-SLA action |
|---|---|---|---|
| Bloomberg-style price feed | 06:00 GMT daily | Automated file-arrival check | Escalate to Vendor Relationship Owner if not received by 07:00 |
| Refinitiv-style price feed | 06:30 GMT daily | Automated file-arrival check | Escalate to Vendor Relationship Owner if not received by 07:30 |
| Internal system snapshot | 05:30 GMT daily | Automated file-arrival check | Escalate to Internal Systems Team if not received by 06:00 |

## Exception response SLA (from `../dq_rules/dq_rule_catalog.md`)

| Severity | Response SLA | First responder | Escalation path if unresolved |
|---|---|---|---|
| Critical | Investigate within 1 hour; escalate if unresolved in 4 hours | Data Operations Analyst | → Data Governance Lead → Head of Data Operations |
| High | Investigate same business day | Data Operations Analyst | → Data Governance Lead (next business day if unresolved) |
| Medium | Investigate within 2 business days | Data Operations Analyst | → Data Governance Lead (weekly review) |
| Low | Batch review weekly | Data Operations Analyst | Logged in monthly DQ scorecard only |

## Escalation triggers beyond individual exceptions

| Trigger | Action |
|---|---|
| Same security has 3+ exceptions in a rolling 5-day window | Flag for a dedicated RCA (pattern suggests a systemic issue, not a one-off) |
| A single vendor's exception rate exceeds 2% of daily volume | Escalate to Vendor Relationship Owner for a formal data quality conversation |
| A CRITICAL exception is unresolved after 4 hours | Auto-escalate to Head of Data Operations regardless of first responder status |
| Feed missed 2+ days in a rolling week | Escalate to Vendor Relationship Owner / Internal Systems Team lead, not just the daily monitor |

## Daily monitoring workflow

1. Feeds land (or don't) against the delivery SLA table above.
2. `reconciliation.py` runs against the day's feeds once all three sources have
   arrived (or after the delivery SLA cutoff, whichever is earlier — a late vendor
   doesn't block reconciliation of the sources that did arrive).
3. `exception_report.csv` is triaged in severity order (Critical → High → Medium → Low).
4. Each exception is assigned an owner per the RACI in
   `../governance/investment_data_governance_framework.md` and tracked to resolution.
5. Persistent/pattern issues (see escalation triggers above) get raised beyond
   individual exception handling, into the DQ scorecard and, if needed, a vendor
   conversation.
