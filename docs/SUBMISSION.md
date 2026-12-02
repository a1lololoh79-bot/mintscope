# Submission pack - Long Tail hackathon, AI Agents track

Everything the listing asks for, in the order the judge will look for it.

## Project

**MintScope** - autonomous due diligence for Solana tokens. Give it a mint
address; it joins CoinGecko market and onchain data with Solana RPC state, scores
nine deterministic rules, and writes a report where every figure carries the
fetch that produced it.

- Public repo: https://github.com/a1lololoh79-bot/mintscope
- Demo video (2:48, under the 3-minute cap): https://github.com/a1lololoh79-bot/mintscope/releases/download/v1.0.0/mintscope-demo.mp4
- Built: 2026-12-02 (first commit inside the 1-15 Dec window)
- Track: AI Agents · deadline 2026-12-15 23:59 UTC · 27 submissions when last checked

## The problem it picks

The long tail is where retail gets hurt: a token with $4k of liquidity, a live
mint authority and 85% of supply in ten wallets is one click away from a token
with $4M of liquidity and revoked authorities. The facts that separate them live
in three places that don't talk to each other - CoinGecko market data, CoinGecko
onchain pools, and Solana chain state. MintScope joins them and prints its work.

## How Coingecko API is used

| Endpoint | What it contributes |
|---|---|
| `/coins/solana/contract/{mint}` | price, market cap, FDV, 24h volume, circulating supply |
| `/onchain/networks/solana/tokens/{mint}` | total reserve, FDV, 24h onchain volume, top pool ids |
| `/onchain/networks/solana/tokens/{mint}/pools?sort=h24_volume_usd_desc` | the deep pool actually trading the token: reserves, pool age, 24h buys/sells, buyers/sellers |

The deepest pool is selected explicitly and named in the report. Liquidity,
turnover, pool age and the price-impact estimate all come from those onchain
fields - they are the core of the verdict, not decoration.

## How Solana is used

| Call | What it contributes |
|---|---|
| `getAccountInfo` (jsonParsed) | decimals, supply, **mint authority**, **freeze authority**, Token-2022 extensions |
| `getTokenSupply` | supply cross-check |
| `getTokenLargestAccounts` | top-10 holder share - the check CoinGecko cannot answer |

Two RPC endpoints with retry/backoff. When `getTokenLargestAccounts` is refused
(free tiers 403/429 it), the agent falls back to the public RugCheck report,
labels that row `rugcheck-fallback` in the report and the ledger, and caches the
shaped numbers for six hours. If that also fails the check stays UNKNOWN and caps
the score - the agent never invents a number.

## Why it is an agent, not a dashboard

`python3 -m mintscope watch` re-audits a watchlist on an interval, appends a JSONL
journal, and raises an alert only when a score falls by more than a threshold, so
silence means nothing changed. It runs unattended on a 2-core box: ~11s per token
with the holder cache warm, no GPU.

## Judging rubric, addressed

- **Usefulness**: answers "can I actually get out of this position", the question
  a chart cannot answer.
- **Coingecko data at work**: the liquidity, turnover, age and slippage checks
  are computed from onchain endpoints; removing the key degrades the report
  visibly instead of silently.
- **Execution**: stdlib only, `git clone && python3 -m mintscope audit <mint>` -
  nothing to install, `python3 -m unittest discover -s tests` runs the 13 tests.
- **Solana integration**: authority and holder facts are read from chain, and the
  report names the exact RPC method behind each.
- **Design and demo**: one self-contained HTML report, no external assets; the
  3-minute video walks a real mint from command to verdict.

## Evidence

- `docs/screenshots/01-verdict.png` - verdict and score
- `docs/screenshots/02-numbers.png` - headline figures with sources
- `docs/screenshots/03-checks.png` - per-check inputs
- `docs/screenshots/04-ledger.png` - the source ledger
- `reports/` - example JSON bundles from real runs

## Honest limits (stated in the README too)

- Price impact is a constant-product estimate, labelled as such.
- Concentration treats pool vaults as holders; it is a conservative signal.
- Liquidity is the deepest pool, not the sum of all pools.
- Not investment advice.
