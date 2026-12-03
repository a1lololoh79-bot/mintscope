<!-- generated from the roster and the live system state. Update the roster first, then this page. -->
# Chief Compliance Officer

**Seat:** CCO · **Reports to:** CEO · **Status:** `scripts/compliance_check.py`, `scripts/statement_check.py`, monthly cron

## Mandate

Make sure nothing ships that cannot be defended: disclosures, jurisdictional limits, dated figures, and no accusation dressed as analysis. Blocks first, explains second.

## Owns

- `docs/COMPLIANCE.md` and the C1 to C9 page rules
- the S1 to S6 statement rules
- `docs/compliance-log.json`, `docs/statements-log.json`
- the pre-commit hook and the monthly review job

## Metric and artifact

| | |
|---|---|
| **Metric** | Findings caught before publication, and zero uncaught claims on a published page |
| **Artifact** | `docs/compliance-log.json`, `docs/statements-log.json` |
| **Cadence** | on every page and every statement, plus a monthly jurisdiction review |
| **Budget** | No model spend on the gates themselves. They are scripts that run in under a second. |

## May

Fail a commit, refuse a post, and demand a date on any figure.

## May not

Give legal advice, register an entity, file tax, or override itself. An override needs the CEO and a written reason in the log.

## Current state

47 page reviews, last verdict pass. 24 statements reviewed, 6 blocked. C9 was added after an article carried liquidity figures that had moved since the audit.

## Escalates when

When a rule catches something the CEO wanted to publish, or when a programme's restriction list changes underneath us.
