# btc safe coin (btc safe) - MintScope audit

Mint `5Bro9mGn3jBbodCNaGQF6Cs8cjpw7q7bFM8izqstWV1X`  
Generated 2026-12-03T08:16:38Z by MintScope 1.0

## Verdict: HIGH RISK - 55.0/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 5 pass, 0 warn, 2 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000791394 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $79,139 | CoinGecko market data |
| 24h volume | $2.51M | CoinGecko onchain pools |
| Pooled liquidity | $143,958 | CoinGecko onchain pools |
| Pool age | 0.5 h | CoinGecko onchain pools |
| Top-10 holder share | 98.09% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [PASS] Trading liquidity (weight 0.20)

$143,958 pooled, which clears the $25,000 floor.

Inputs used: `liquidity_usd=143958.0237`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=143958.0237`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 17.46x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=2512904.68206205`, `liquidity_usd=143958.0237`, `volume_to_liquidity=17.456`

Sources: s2

### [FAIL] Holder concentration (weight 0.16)

The ten largest accounts hold 98.1% of supply; a single seller can clear the book.

Inputs used: `top10_share_pct=98.09`, `ceiling_pct=60.0`

Sources: s3, s4

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4

### [FAIL] Pool age (weight 0.08)

The main pool is 0.5h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T07:45:13Z`, `age_hours=0.5`, `floor_hours=72.0`

Sources: s2

### [PASS] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 0.69% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=143958.0237`, `estimated_impact_pct=0.69`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

No Token-2022 extensions that change transfer behaviour were found.

Inputs used: `program=spl-token`, `extensions=[]`

Sources: s3, s4

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=79139.3853562344`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/5Bro9mGn3jBbodCNaGQF6Cs8cjpw7q7bFM8izqstWV1X | 200 | 2026-12-03T08:16:37Z | `243e78e4a5a0cb6d` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/5Bro9mGn3jBbodCNaGQF6Cs8cjpw7q7bFM8izqstWV1X/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T08:16:38Z | `7cfae6464ef0c8fe` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T08:16:38Z | `dbe34bd803680b1d` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T08:16:38Z | `3699faaa74df5975` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._