# 0.2863, 0.3059, 0.3333 (INU) - MintScope audit

Mint `GUMgs4CpbMJ6PWNCweQQGVf16isGyUcd2nK7XY2iwTZF`  
Generated 2026-12-08T23:15:16Z by MintScope 1.0

## Verdict: HIGH RISK - 55.0/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 4 pass, 1 warn, 2 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.3525 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $352.45M | CoinGecko market data |
| 24h volume | $2.07M | CoinGecko onchain pools |
| Pooled liquidity | $25,460 | CoinGecko onchain pools |
| Pool age | 2.9 h | CoinGecko onchain pools |
| Top-10 holder share | 99.22% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [PASS] Trading liquidity (weight 0.20)

$25,460 pooled, which clears the $25,000 floor.

Inputs used: `liquidity_usd=25460.1821`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=25460.1821`, `market_cap_usd=None`

Sources: s2

### [WARN] Volume against liquidity (weight 0.10)

24h volume is 81.4x the pooled liquidity, a level that often means wash or incentive-driven churn rather than steady demand.

Inputs used: `volume_24h_usd=2072287.10702166`, `liquidity_usd=25460.1821`, `volume_to_liquidity=81.393`

Sources: s2

### [FAIL] Holder concentration (weight 0.16)

The ten largest accounts hold 99.2% of supply; a single seller can clear the book.

Inputs used: `top10_share_pct=99.22`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 2.9h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-08T20:23:41Z`, `age_hours=2.9`, `floor_hours=72.0`

Sources: s2

### [PASS] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 3.78% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=25460.1821`, `estimated_impact_pct=3.78`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=352451221.909491`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 91.37% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 4 program-held account(s) worth 0.78% of supply (bonding curve or AMM vault), leaving 6 wallet(s) holding 99.22%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/GUMgs4CpbMJ6PWNCweQQGVf16isGyUcd2nK7XY2iwTZF | 200 | 2026-12-08T23:15:15Z | `5c8e6ba261a34009` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/GUMgs4CpbMJ6PWNCweQQGVf16isGyUcd2nK7XY2iwTZF/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-08T23:15:15Z | `27b4ca0ea3720b6e` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-08T23:15:15Z | `752c5fa1255189d8` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-08T23:15:16Z | `7281d821769129da` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-08T23:15:16Z | `0b6c266a34e99537` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-08T23:15:16Z | `306b8b139db2c659` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._