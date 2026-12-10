# QUANTUM BITCOIN (Qbit) - MintScope audit

Mint `6ubJLuQvC6MMXwVEPWRchG8a1AofpBqSwh3UqGgVbonk`  
Generated 2026-12-10T07:48:07Z by MintScope 1.0

## Verdict: HIGH RISK - 48.1/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 1 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0740 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $59,182 | CoinGecko market data |
| 24h volume | $16,556 | CoinGecko onchain pools |
| Pooled liquidity | $0.0009052495 | CoinGecko onchain pools |
| Pool age | 3.6 h | CoinGecko onchain pools |
| Top-10 holder share | 0.28% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$0 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=0.00090524948231896`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=0.00090524948231896`, `market_cap_usd=None`

Sources: s2

### [WARN] Volume against liquidity (weight 0.10)

24h volume is 18288479.9x the pooled liquidity, a level that often means wash or incentive-driven churn rather than steady demand.

Inputs used: `volume_24h_usd=16555.6369257457`, `liquidity_usd=0.00090524948231896`, `volume_to_liquidity=18288479.86`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 0.3% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=0.28`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 3.6h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-10T04:10:53Z`, `age_hours=3.6`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 100.0% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=0.00090524948231896`, `estimated_impact_pct=100.0`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=59182.0679841766`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- Holder concentration excludes 3 program-held account(s) worth 99.72% of supply (bonding curve or AMM vault), leaving 6 wallet(s) holding 0.28%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/6ubJLuQvC6MMXwVEPWRchG8a1AofpBqSwh3UqGgVbonk | 200 | 2026-12-10T07:48:05Z | `73c3a2003f624823` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/6ubJLuQvC6MMXwVEPWRchG8a1AofpBqSwh3UqGgVbonk/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-10T07:48:06Z | `a83e98fd4193042e` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T07:48:06Z | `41f67a148343248b` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T07:48:06Z | `36c5133709ce5b31` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T07:48:07Z | `b73dcdad48440cd6` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T07:48:07Z | `d62dac8d9a590d87` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._