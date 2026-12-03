# cat cow ($CCOW) - MintScope audit

Mint `9w3QqwRxJfYdqgvpQVHaqxo9Y3AndsUvBrRAjiJkpump`  
Generated 2026-12-03T07:22:29Z by MintScope 1.0

## Verdict: EXTREME RISK - 35.0/100

The measurable factors are bad or unknown. There is no evidence here that supports trading it.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 0 warn, 4 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000019157 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $3,831 | CoinGecko market data |
| 24h volume | $21.0174 | CoinGecko onchain pools |
| Pooled liquidity | $1,497 | CoinGecko onchain pools |
| Pool age | 1.7 h | CoinGecko onchain pools |
| Top-10 holder share | 100.00% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1,497 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=1496.5008`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=1496.5008`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 0.01x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=21.0174426981`, `liquidity_usd=1496.5008`, `volume_to_liquidity=0.014`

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

The main pool is 1.7h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T05:40:12Z`, `age_hours=1.7`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 40.1% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=1496.5008`, `estimated_impact_pct=40.06`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=3831.4493634532`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/9w3QqwRxJfYdqgvpQVHaqxo9Y3AndsUvBrRAjiJkpump | 200 | 2026-12-03T07:22:28Z | `59727b18331706b7` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/9w3QqwRxJfYdqgvpQVHaqxo9Y3AndsUvBrRAjiJkpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T07:22:29Z | `22e9e3dafabece1f` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T07:22:29Z | `5a57a070af0e5a8f` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T07:22:29Z | `7af529bdf7e37667` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._