# Screaming Vandal (SCRVAN) - MintScope audit

Mint `8CJnhnyCxMA2js9eyCVBA29UAVC7GJPsH1udHdSRpump`  
Generated 2026-12-03T07:23:29Z by MintScope 1.0

## Verdict: HIGH RISK - 50.7/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 2 warn, 2 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000110335 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $22,067 | CoinGecko market data |
| 24h volume | $325.4462 | CoinGecko onchain pools |
| Pooled liquidity | $8,319 | CoinGecko onchain pools |
| Pool age | 8.0 h | CoinGecko onchain pools |
| Top-10 holder share | 100.00% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [WARN] Trading liquidity (weight 0.20)

$8,319 of pooled liquidity is under the $25,000 floor.

Inputs used: `liquidity_usd=8318.8996`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=8318.8996`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 0.04x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=325.4462180784`, `liquidity_usd=8318.8996`, `volume_to_liquidity=0.039`

Sources: s2

### [FAIL] Holder concentration (weight 0.16)

The ten largest accounts hold 100.0% of supply; a single seller can clear the book.

Inputs used: `top10_share_pct=100.0`, `ceiling_pct=60.0`

Sources: s3, s4

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4

### [FAIL] Pool age (weight 0.08)

The main pool is 8.0h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-02T23:21:39Z`, `age_hours=8.0`, `floor_hours=72.0`

Sources: s2

### [WARN] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 10.7% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=8318.8996`, `estimated_impact_pct=10.73`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=22066.9739386794`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/8CJnhnyCxMA2js9eyCVBA29UAVC7GJPsH1udHdSRpump | 200 | 2026-12-03T07:23:28Z | `b2a1c7bc3a346f33` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/8CJnhnyCxMA2js9eyCVBA29UAVC7GJPsH1udHdSRpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T07:23:28Z | `c03e9eb5cd03d3d3` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T07:23:28Z | `cf27188fc0a8411e` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T07:23:29Z | `952c1d10b070af18` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._