# Fredo (FREDO) - MintScope audit

Mint `GGmQKZ9rT1W9N8cHkhXarRBomVuUvs5sFs4VP7gngPk2`  
Generated 2026-12-03T11:16:41Z by MintScope 1.0

## Verdict: HIGH RISK - 42.5/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 0 warn, 4 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000019466 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $1,947 | CoinGecko market data |
| 24h volume | $0.0000014918 | CoinGecko onchain pools |
| Pooled liquidity | $1,403 | CoinGecko onchain pools |
| Pool age | 7.7 h | CoinGecko onchain pools |
| Top-10 holder share | 0.22% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1,403 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=1403.3746`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=1403.3746`, `market_cap_usd=None`

Sources: s2

### [FAIL] Volume against liquidity (weight 0.10)

24h volume is 0.000x the pooled liquidity: the market is effectively dormant.

Inputs used: `volume_24h_usd=1.491807348e-06`, `liquidity_usd=1403.3746`, `volume_to_liquidity=0.0`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 0.2% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=0.22`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 7.7h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T03:36:50Z`, `age_hours=7.7`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 41.6% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=1403.3746`, `estimated_impact_pct=41.61`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

No Token-2022 extensions that change transfer behaviour were found.

Inputs used: `program=spl-token`, `extensions=[]`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=1946.57620314`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- Holder concentration excludes 1 program-held account(s) worth 99.78% of supply (bonding curve or AMM vault), leaving 9 wallet(s) holding 0.22%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/GGmQKZ9rT1W9N8cHkhXarRBomVuUvs5sFs4VP7gngPk2 | 200 | 2026-12-03T11:16:40Z | `83dc53d7e7148cb0` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/GGmQKZ9rT1W9N8cHkhXarRBomVuUvs5sFs4VP7gngPk2/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T11:16:40Z | `f2b1117dea80c709` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:40Z | `44083ab7fdb4f2b1` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:41Z | `fef277f41e429da1` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:41Z | `80562c079ccc51bd` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:41Z | `46f97f3bd69ddc6b` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._