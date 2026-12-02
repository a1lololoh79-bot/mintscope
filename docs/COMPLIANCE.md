# Compliance policy — affiliate content

This is an enforcement record, not legal advice. No lawyer has reviewed it. It
encodes the rules that are public, mechanical and checkable, so that every page
we publish can show what was verified before it went live.

## The three risks this exists for

1. **Undisclosed promotion.** Paying for placement without a clear, proximal
   disclosure breaches FTC 16 CFR Part 255 (US), the UK CAP Code, and most
   affiliate program terms. A buried "affiliate link" line at the bottom of a
   long page is not enough; the disclosure sits where the link sits.
2. **Promoting into a restricted jurisdiction.** Programs publish excluded
   countries and geoblock their products. Pushing a link to a reader in a
   restricted country creates the exposure, and program terms terminate over it.
   Binance additionally carries a public warning from Malaysia's Securities
   Commission, so Malaysian targeting is off-limits for that link regardless of
   what Binance's own list says.
3. **Unverifiable financial claims.** Percentages, returns, "safe", "guaranteed"
   or implied advice. Every number on a page must trace to a named source, and
   every page must say it is not investment advice.

## Rules enforced on every page (scripts/compliance_check.py)

| ID | Rule | Fails when |
|---|---|---|
| C1 | Affiliate disclosure | an affiliate link exists and no disclosure text appears on the page |
| C2 | Disclosure proximity | disclosure is present but not within the same section as the link |
| C3 | Sponsored rel | an outbound affiliate link lacks `rel="sponsored"` |
| C4 | Not-advice statement | page has financial content but no "not investment advice" line |
| C5 | Prohibited claims | page contains "guaranteed", "risk-free", "will make you", "can't lose" |
| C6 | Jurisdiction notice | page links to an exchange but does not state that promotion excludes restricted jurisdictions |
| C7 | Sourced figures | page states percentages/dollar figures but links to no source or dataset |
| C8 | Malaysian targeting | page mentions Malaysia alongside an exchange affiliate link |

## Jurisdiction map (verified 2026-12-02)

| Program | Restricted / excluded | Our action |
|---|---|---|
| Binance | EU/EEA, UK, USA, Singapore, Hong Kong + prohibited countries; SC Malaysia has issued a public warning | global English audience; no Malaysian targeting, no local-language pages |
| Nansen | Bhutan, Singapore, Cuba, Iran, North Korea, Syria, Ukraine regions; US/UK for perps | avoid SG/UK perp promotion |
| Bybit | affiliate rejected a Malaysia-based applicant outright | not used |
| Coinbase | "qualified businesses" framing | not applied |

Re-verify the lists monthly; programs change them without notice. When a list
changes, the compliance log records the date and the pages re-checked.

## What the officer does

- **Blocks, doesn't advise.** The checker returns pass/fail per rule and exits
  non-zero, so a failing page cannot be pushed without an explicit override
  recorded in the log.
- **Keeps a record.** `docs/compliance-log.json` gets one entry per review: page,
  timestamp, rules version, findings, verdict, reviewer.
- **Watches the sources.** Monthly: program terms pages, restricted-country
  lists, and the FTC/CAP disclosure guidance. Any change is logged and the
  affected pages re-run.
- **Refuses the edges.** No "funded account guaranteed", no return claims, no
  promotion into a restricted country, no incentive-for-signup schemes.

## Overrides

An override is allowed only with a written reason in the log. Two examples that
would qualify: a page that intentionally compares restricted jurisdictions
without promoting entry; a page whose affiliate link is inert (no acceptance).

## Limits

This function cannot give legal advice, cannot register a business, cannot file
tax, and cannot know a reader's actual location. It reduces the chance of a
self-inflicted, documented breach. If affiliate income becomes material, the
next step is a real adviser in the operating jurisdiction — that is a decision
for the owner, not for this agent.
