# PensionGuard L1 DLP Triage Runbook

**Owner:** Data Security Operations (L1) | **Escalation:** Data Security Engineering (L2) | **Version:** 1.0 | **Review:** quarterly

> All data referenced in this lab is synthetic. No real persons.

## 1. Purpose
This runbook sets out how L1 analysts triage Microsoft Purview DLP alerts consistently. The goal is to protect member data, meet UK GDPR and Consumer Duty obligations, and keep audit-ready evidence for every decision.

## 2. Scope
- **Policy:** PG-DLP-01 Member Data External Sharing (Exchange, SharePoint, OneDrive)
- **Rules:**
  - R1 Low volume member PII (warn, override allowed)
  - R2 Bulk NINO extract (block)
  - R3 Special category label (block)
- **Alert sources:** the Purview DLP Alerts page and Microsoft Defender XDR Incidents

## 3. Severity and SLA

| Priority | Typical trigger | Acknowledge | Triage complete |
|---|---|---|---|
| P1 | R2 bulk extract, or R3 special category data that left the organisation | 30 min | 4 hours |
| P2 | R3 blocked attempt; R1 with a suspicious override justification | 2 hours | 1 business day |
| P3 | R1 with a valid business justification | 1 business day | 3 business days |
| P4 | Confirmed false positive | 3 business days | 5 business days |

## 4. Triage procedure

### Step 1: Acknowledge
Assign the alert to yourself in Purview and set its status to **Investigating**. Open a Jira ticket with the alert ID.

### Step 2: Gather context
Record the following:
- Who: the user and their department
- What: which rule, which sensitive info type, how many instances, which label
- Where: email or file share, and the recipient domain
- When: the timestamp
- Action taken: blocked, warned or overridden

Use the alert details, Activity explorer, and an audit log search on the user and time window.

### Step 3: Validate the match
- **True positive:** genuine member PII.
- **False positive:** lookalike data, for example a date or reference number matching the sort code pattern.
  - Record which pattern matched.
  - Raise a tuning request to L2 with a sample.

### Step 4: Assess business justification
- Is the recipient an approved third party? Check the supplier register, for example the outsourced administrator.
- Is a secure channel available instead, such as the member portal or encrypted email?
- Was the override justification specific and credible?

### Step 5: Decide and act

| Outcome | Action |
|---|---|
| False positive | Close as FP and raise a tuning request |
| Legitimate business need | Close and recommend the secure channel to the user |
| Policy breach, no data left | Educate the user, notify their line manager, close |
| Data left the organisation | Escalate to L2 and the DPO immediately (P1). Start the 72-hour ICO breach assessment clock |
| Possible fraud or pension scam | Escalate to Fraud and L2 (P1). Do not contact the member until Fraud advises |

### Step 6: Document for audit
The ticket must record:
- the evidence and screenshots
- the decision and the reasoning behind it
- who was notified and when

Close the alert in Purview with a matching comment.

## 5. Scenario playbooks

### 5.1 Bulk member extract emailed externally (R2)
1. Confirm the block held and no copy left via another channel.
2. Check whether the recipient is an approved supplier.
3. Escalate as P1 to L2 even when blocked, because a bulk extract attempt is high risk.
4. Reference case: ICO fined Capita £14m (2025) after a breach exposing pension members' data.

### 5.2 Transfer request with pension scam red flags
**Indicators:**
- receiving scheme not on the FCA register
- early release before age 55 (57 from 2028)
- "loan" or cashback offers
- cold calls or pressure to act quickly

**Actions:**
1. Escalate to Fraud.
2. Follow the TPR and FCA scam guidance.
3. Record which red flags were present.

### 5.3 Special category data shared externally (R3)
Health data is special category data under UK GDPR Article 9.
1. Confirm the label was applied correctly.
2. Escalate as P2, or P1 if the data was accessed externally.

### 5.4 Override with weak justification (R1)
Examples of weak justifications: "test", "ok", or a blank reason.
1. Contact the user.
2. Confirm the recipient.
3. Educate the user. Repeat offenders go to their line manager.

## 6. KRIs reported weekly
- Alert volume by rule
- False positive rate
- Mean time to acknowledge
- Mean time to triage
- SLA breaches
- Override rate
- P1 count

## 7. Control mapping

| Control | Requirement | How this runbook supports it |
|---|---|---|
| ISO 27001 A.5.12 / A.5.13 | Classification and labelling | Labels drive R3 |
| ISO 27001 A.8.12 | Data leakage prevention | PG-DLP-01 rules |
| ISO 27001 A.5.24 to A.5.28 | Incident management and evidence | Steps 1 to 6 |
| NIST CSF 2.0 DE.AE / RS.AN | Detect and analyse | Triage steps 2 to 4 |
| UK GDPR Art. 32, 33 | Security of processing, 72-hour breach notification | Step 5 escalation |