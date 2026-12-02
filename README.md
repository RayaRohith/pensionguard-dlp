# PensionGuard DLP Ops

**A Microsoft Purview Data Loss Prevention lab for a simulated UK pension provider, run the way an L1 data security team works.**

PensionGuard is a fictional pension provider that holds member National Insurance numbers, bank details and health data. This lab protects that data across Exchange, SharePoint and OneDrive. Sensitive data is classified with sensitivity labels, detected with built-in and custom sensitive info types, and enforced with tiered DLP rules. Every alert is triaged with a documented L1 runbook.

> **Lab, not production.** Built in a Microsoft 365 E5 trial tenant. All data is synthetic, generated in Python, and represents no real person.

## Why this matters
Pension providers hold some of the most sensitive personal data in financial services. In 2025 the ICO fined Capita £14m after a breach that exposed pension members' NI numbers, bank details and passport scans. DLP and access governance are the controls that stop that happening.

## What's built

| Component | Detail | Status |
|---|---|---|
| Tenant | Microsoft 365 (Office 365 E5) trial, 3 staff personas: Member Services, Finance, Pension Transfers | Done |
| Audit | Unified audit log enabled via Exchange Online PowerShell (the portal check failed on the new tenant) | Done |
| Sensitivity labels | Public, Internal, Confidential - Customer, Highly Confidential - Special Category; footer marking; justification required to downgrade; default label Internal | Done |
| Custom sensitive info type | UK Bank Sort Code and Account Number: regex primary element, plus account number and banking keywords within 300 characters; High and Medium confidence patterns to suppress date and reference lookalikes | Done |
| DLP policy PG-DLP-01 | R1 low volume PII (1-9 NINO, card or bank details) warns with override; R2 bulk NINO extract (10+) blocks; R3 Special Category label shared externally blocks | Done (deployed) |
| Synthetic data | Python (Faker en_GB): member extract, statements, transfer request with scam red flags, beneficiary nomination, ill-health application, decoys | Done |
| L1 triage runbook | P1-P4 severity and SLAs, 6-step triage, 4 scenario playbooks, ICO 72-hour escalation, KRIs, control mapping | Done |
| Leak tests T1-T5 and alert triage | Email and share tests from each persona, triaged with the runbook | In progress |
| Alert automation | Microsoft Graph `security/alerts_v2` pulled into Jira with priority and SLA, scheduled in GitHub Actions | Planned |
| Weekly KRI report | Alert volume, false-positive rate, time to triage, override rate | Planned |

## DLP rule design

| Rule | Trigger | Action | Severity |
|---|---|---|---|
| R1 | 1-9 NINO, card or sort code matches shared externally | Policy tip; override with business justification | Medium |
| R2 | 10+ NINOs shared externally (bulk extract) | Block, no override | High |
| R3 | File labelled Highly Confidential - Special Category shared externally | Block, no override | High |

A tiered design keeps the business working (staff get warned and can justify) while stopping high-impact leaks outright.

## Test plan

| Test | Persona | Action | Expected |
|---|---|---|---|
| T1 | Member Services | Email a member statement externally | R1 policy tip, Medium alert |
| T2 | Finance | Email the 25-member bank details extract | R2 block, High alert |
| T3 | Pension Transfers | Share the labelled ill-health application | R3 block, High alert |
| T4 | Pension Transfers | Email a transfer request with scam red flags | R1 alert, fraud playbook |
| T5 | Member Services | Email meeting notes containing dates and references | No alert (false-positive check) |

## Repository
```
generate_data.py          Synthetic data generator (seeded, repeatable)
synthetic-data/           Generated test files (synthetic only)
triage/                   L1 DLP triage runbook and playbooks
docs/                     Screenshots of labels, SIT test and DLP rules
```

## Run the generator
```bash
python -m venv .venv && .venv\Scripts\activate
pip install faker python-docx
python generate_data.py
```

## Control mapping
- ISO 27001:2022 A.5.12 and A.5.13 (classification and labelling), A.8.12 (data leakage prevention), A.5.24-A.5.28 (incident management)
- NIST CSF 2.0 PR.DS (data security), DE.AE (adverse event analysis), RS.AN (incident analysis)
- UK GDPR Article 32 (security of processing), Article 33 (72-hour breach notification), Article 9 (special category data)

## Limitations
- Office 365 E5 trial: no Endpoint DLP. The trial expires after 30 days, so configuration and evidence are exported to this repo.
- Lab users only, synthetic data only. Policy tuning reflects lab volumes, not production.
- Data Access Governance (for example Varonis, SharePoint Advanced Management) is not in the trial. A permissions and oversharing report via Microsoft Graph is planned.

## Stack
Microsoft Purview (Information Protection, DLP, Audit), Microsoft Defender XDR, Exchange Online PowerShell, Microsoft 365, Python (Faker, python-docx), GitHub.
