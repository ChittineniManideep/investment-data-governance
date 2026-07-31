# Investment Data Operations & Governance Platform

A portfolio project built after self-assessing against a real Investment Data Analyst
role at a global investment firm. The role is fundamentally a data quality, governance,
and pipeline-monitoring job applied to the investment domain — the assessment showed
every core data-operations skill as a full match, with three gaps specific to the
domain. This project closes those three.

## Gap → deliverable

| Gap flagged | Status | Closed by |
|---|---|---|
| **Financial services experience (1+ yr)** | ❌ Gap | The whole project — every piece below is investment-domain data operations work, not a generic analytics exercise |
| **Investment data feeds (Bloomberg/Refinitiv/FactSet-type)** | 🟡 Partial | `reconciliation/` — a working multi-vendor feed reconciliation engine (Bloomberg-style, Refinitiv-style, internal) with real, varied price/identifier breaks |
| **Investment products (funds, securities, static/dynamic attributes)** | ❌ Gap | `data/` + `dq_rules/` — a security master and fund static dataset with the actual attributes (ISIN/SEDOL/CUSIP, coupon, maturity, NAV frequency, share class) a real data ops team governs |
| **System/UAT testing** | 🟡 Partial | `uat/uat_test_plan.md` — a full UAT test plan for onboarding a new vendor feed, including seeded-break test cases and a defect log template |

## Structure

```
investment-data-governance/
├── data/                        ← synthetic security master, fund static, 3 vendor feeds
├── reconciliation/
│   └── reconciliation.py        ← multi-source break detection engine
├── dq_rules/
│   ├── dq_rule_catalog.md        ← 13 DQ rules across 6 dimensions, static + dynamic
│   └── dq_checks.sql             ← SQL checks for the static-data rules
├── rca/
│   └── worked_rca_cases.md       ← 2 real exceptions, investigated to resolution
├── uat/
│   └── uat_test_plan.md          ← 10 UAT test cases for new feed onboarding
├── governance/
│   └── investment_data_governance_framework.md   ← CDE register, RACI, DQ scorecard
├── sla_monitoring/
│   └── sla_escalation_matrix.md  ← delivery SLAs, exception response SLAs, escalation triggers
├── scripts/
│   └── generate_investment_data.py
└── README.md
```

## What makes this more than a demo

The reconciliation engine isn't run against clean, made-up numbers — the synthetic
feed generator deliberately seeds realistic break types (stale prices, cross-vendor
price discrepancies, missing feed days, ISIN transposition errors) so
`reconciliation.py` has genuine exceptions to find. Running it produces **436
exceptions across 4 break types**, which is what the RCA and UAT deliverables are then
built on top of — the RCA cases in `rca/worked_rca_cases.md` are two of those real
exceptions, not invented examples.

## How to run it

```bash
cd scripts && python3 generate_investment_data.py   # regenerate the sample dataset
cd ../reconciliation && python3 reconciliation.py    # run reconciliation, writes exception_report.csv
```

## Positioning note

This is explicitly a domain-transition project, not a claim of financial services
tenure. The data operations discipline (DQ rules, RCA, governance, SLA-driven
monitoring) is the same discipline already proven at Tiger Analytics and in the
Manufacturing Data Governance Framework project — this project shows that discipline
applied to investment-specific attributes and vendor feed types, which is the actual
skill the JD is testing for once you read past the "Financial Services" line item.

## Disclaimer

All security, fund, and pricing data is synthetic and illustrative — not derived from
any specific firm, vendor, or confidential source.

## Author

Siva Kumar Thandra — Data Analyst, MSc Data Analytics (TU Dublin)
