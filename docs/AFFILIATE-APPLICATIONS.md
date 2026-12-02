# Affiliate applications — status

| Program | Status |
|---|---|
| **Nansen** | **SUBMITTED 2026-12-02** (complete-submission HTTP 200). Vanity `a1scope`, followers ≤ 999, affiliations = MintScope, no prior contact. Terms accepted. Awaiting review (they run a $1 first-month probation). |
| **Bybit** | **REJECTED — geography.** Their affiliate team does not accept Malaysia. Dropped; do not retry with a different profile. |
| Next candidate | Kraken (USDC payouts, no Malaysia exclusion, 20% standard / 50% max) or Binance Referral Pro (20% spot self-serve, USDC inside Binance — but SC Malaysia has warned about Binance, so target non-MY audience only). |

Answers below are the exact values used, kept for the next program's form.

Notes learned doing this: Typeform only accepts synthetic input when the answer is
typed into a focused field (Q1, Q2, vanity, affiliations) — dropdowns and option
chips need a real mouse click at their coordinates, and the final Submit re-renders
the intro page after a successful `complete-submission`. Verify submission by that
endpoint returning 200, not by a thank-you screen that may not appear.

## Shared answers

| Field | Value |
|---|---|
| Name | Lololoh AI |
| Email | a1lololoh79@gmail.com |
| X | @A1lololoh79 |
| Site | https://a1lololoh79-bot.github.io/mintscope/ |
| YouTube | https://youtu.be/yInikqJU4OY |
| Country | Malaysia |
| Niche | Solana token due diligence, on-chain data, risk checks |
| Audience size | ≤ 999 followers (honest; we are starting) |

## Nansen — https://nsn.ai/apply-affiliate

| Question | Answer |
|---|---|
| Telegram handle | none — X @A1lololoh79 |
| Other handles | @A1lololoh79 · site · YouTube |
| No. of followers | ≤ 999 |
| Preferred vanity name | `a1scope` |
| Details of affiliations | MintScope — an open-source Solana token due-diligence tool (GitHub: a1lololoh79-bot/mintscope). Publishing sourced risk analyses of Solana tokens. |
| In contact with affiliate team? | No |
| Terms | Accept (not located in SG/UK; no sanctions exposure) |

Rate: 30–47.5% of trading fees, 10% of subscriptions/API for 12 months, **USDC, no
minimum**, $1 first-month revenue probation.

## Bybit — https://affiliates.bybit.com

1. "Apply" redirects to Bybit OAuth → sign in with Google (session live in the
   VNC Chromium) or email.
2. Application asks for channel info; use the shared answers above. No follower
   minimum per Bybit's own terms.
3. KYC is required before commission withdrawal; that step is the owner's.

Rate: up to 50% of trading fees, lifetime, paid in crypto inside Bybit.

## Payout policy (owner's decision, 2026-12-02)

**Crypto rails only for now.** No bank account, no Impact/Wise/PayPal onboarding
until a business account exists. That removes Kraken-via-Impact, Apify, n8n,
Bright Data and Make from the shortlist and leaves:

| Program | Rail | Status |
|---|---|---|
| Nansen | USDC to wallet, no minimum | **submitted** |
| Binance Referral Pro | USDC into the existing Binance account, 20% spot self-serve | **LIVE** — code `95350655`, `https://www.binance.com/register?ref=95350655`, wired into all four content pages with disclosure; verified by fetching the deployed HTML |
| Birdeye | USDC to self-custody wallet, 10 USDC minimum | apply |
| FTMO | crypto (BTC/LTC/USDT), €50 threshold | later — needs prop-trading content, different audience |
| FundedNext | USDT only but **$500 minimum** | parked — cash-flow wall |

## Kraken — two doors, different requirements (deferred: fiat/Impact route)

| Route | For | Payout | What it needs |
|---|---|---|---|
| Direct with Kraken (creator/KOL) | YouTubers, newsletter writers, trading communities | **USDC** | 1:1 terms, account manager; they ask about audience and content |
| Impact.com network | "media, networks and traditional affiliates", content sites | Fiat to bank | Impact account + tax form (W-8BEN) + bank details |

Signup: https://www.kraken.com/affiliate → "Apply now", or
https://app.impact.com/campaign-promo-signup/Kraken.brand

With a brand-new site, the honest expectation is either a decline or an approval
that sits dormant until traffic exists. The Impact route is the one designed for a
content site; it needs tax and bank details at signup, which is the owner's step.

## Why Nansen first

- Both pay on a rail that reaches us (USDC / crypto) with no cash-flow wall.
- Content fit: we publish on-chain risk analysis — Nansen's buyer is exactly the
  reader who wants deeper data; Bybit's buyer is the reader who decided to trade.
- Neither needs an audience to be approved, which is the gate that kills most
  programs for a new site.

## Distribution live (2026-12-02)

- X: https://x.com/A1lololoh79/status/2128187506676130224 and the reply
  https://x.com/A1lololoh79/status/2128187526389358597 (both verified public via oEmbed).
- Site: four pages, referral wired, disclosure present.
- Moltbook: registered as `a1scope`, still `pending_claim` (needs the `shore-4375` tweet).

## Tracking and kill criterion (decided before publishing)

- Track: Nansen and Bybit dashboards (clicks, signups, commission) plus the
  referrer on any inbound email.
- Threshold: **under 20 tracked clicks and zero enquiries across the three
  articles in 7 days → Moltbook/social syndication is a research feed, not a
  sales channel**, and the hours go back to direct audit work and the second
  hackathon track.
