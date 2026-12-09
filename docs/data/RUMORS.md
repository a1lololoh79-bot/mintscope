# GIGA RUMORS (RUMORS) - MintScope audit

Mint `2gTvntPKvMxvwBKTn8dVH4PEZGyNqzgMGZeHq1tzpump`  
Generated 2026-12-09T01:19:08Z by MintScope 1.0

## Verdict: HIGH RISK - 54.4/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 4 pass, 0 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000022641 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $2,264 | CoinGecko market data |
| 24h volume | $2,357 | CoinGecko onchain pools |
| Pooled liquidity | $1,796 | CoinGecko onchain pools |
| Pool age | 2.6 h | CoinGecko onchain pools |
| Top-10 holder share | 2.91% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1,796 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=1796.2801`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=1796.2801`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 1.31x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=2357.2727672266`, `liquidity_usd=1796.2801`, `volume_to_liquidity=1.312`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 2.9% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=2.91`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 2.6h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-08T22:42:34Z`, `age_hours=2.6`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 35.8% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=1796.2801`, `estimated_impact_pct=35.76`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=2264.0560966181`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- Holder concentration excludes 1 program-held account(s) worth 97.09% of supply (bonding curve or AMM vault), leaving 9 wallet(s) holding 2.91%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/2gTvntPKvMxvwBKTn8dVH4PEZGyNqzgMGZeHq1tzpump | 200 | 2026-12-09T01:19:07Z | `64cfb73bd5312926` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/2gTvntPKvMxvwBKTn8dVH4PEZGyNqzgMGZeHq1tzpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-09T01:19:07Z | `ae23ad2f7b92b049` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-09T01:19:08Z | `f0be05a5e531f36b` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-09T01:19:08Z | `e0a0ba4885b9112a` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-09T01:19:08Z | `4e220a3ffc8caa4e` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-09T01:19:08Z | `5f2578ac5efb8a4f` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._