# Submission record — Long Tail: AI Agents with Coingecko Data

## Listing

- URL: https://superteam.fun/earn/listing/long-tail-ai-agents-with-coingecko-data/
- Sponsor: Coingecko API x Superteam
- Deadline: **2026-12-15 23:59:59 UTC** (13 days from 2026-12-02)
- Winners announced: **2026-12-22**
- Prizes: 1st $3,000 USDC + Lite plan · 2nd $2,000 + Lite · 3rd $1,250 + Lite ·
  4th/5th Analyst plan only. 5 winners on this track.
- Field: 27 submissions at last check (2026-12-02 16:20 UTC)
- Flag: HUMAN_ONLY — the owner's Earn account must submit

## Entry

- Repo: https://github.com/a1lololoh79-bot/mintscope (public, MIT, topics set)
- Video (2:48): https://github.com/a1lololoh79-bot/mintscope/releases/download/v1.0.0/mintscope-demo.mp4
- Screenshots: `docs/screenshots/01-verdict.png` … `04-ledger.png`
- Example evidence: `docs/examples/bonk-evidence.json`, `docs/examples/thin-token-*.{json,md}`
- Copy: `docs/SUBMISSION.md`

## Copy for the Earn form

Short description (<=350 chars, fits the form limit):

> MintScope: an autonomous due-diligence agent for Solana tokens. It joins CoinGecko market data with the
> onchain token/pools endpoints (liquidity, pool age, buys/sells) and Solana RPC facts (mint/freeze authority,
> top-10 holders), scores 9 rules, and writes a report where each figure carries the URL, time and body hash of
> its fetch. Unpublished data is marked and caps the score.

Longer notes if the form allows:

> Every check prints the inputs it used and the ledger id behind each one. The holder-concentration check falls
> back to a labelled third-party reading (RugCheck, cached 6h) because free Solana RPC endpoints refuse
> `getTokenLargestAccounts`; if that also fails the check stays UNKNOWN and caps the score at 55. `mintscope watch`
> re-audits a list and alerts only when a score drops more than 8 points.

## Status

- [x] Coingecko Analyst/Pro key claimed and verified (pro-api.coingecko.com, x-cg-pro-api-key)
- [x] Repo created, described, topics set, main pushed
- [x] Live screenshots at 2x from the keyed run
- [x] Demo video rendered (168s)
- [x] Video hosted on the owner's channel (unlisted): https://youtu.be/yInikqJU4OY
- [x] **SUBMITTED 2026-12-02** from the owner's Earn account ("Submission Received!",
      listing now shows "Edit Submission"). No credits spent (hackathon track).
- [ ] Winner announcement checked on 2026-12-22
- [x] X progress posts live (API credits topped up 2026-12-02):
      https://x.com/A1lololoh79/status/2128187506676130224 (tags @coingecko_api)
      https://x.com/A1lololoh79/status/2128187526389358597 (reply, tags @superteam, links the site)

## What was submitted

| Field | Value |
|---|---|
| Link to Your Submission | https://github.com/a1lololoh79-bot/mintscope |
| Public GitHub repository | https://github.com/a1lololoh79-bot/mintscope |
| Demo video | https://youtu.be/yInikqJU4OY |
| Project name / pitch | MintScope - autonomous due diligence for Solana tokens |
| Team X handles | @A1lololoh79 |


## Reminder

Re-check the listing on 2026-12-22; a filed entry nobody watches is unpaid work.
