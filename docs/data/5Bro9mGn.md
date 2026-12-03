# btc safe coin (btc safe) - MintScope audit

Mint `5Bro9mGn3jBbodCNaGQF6Cs8cjpw7q7bFM8izqstWV1X`  
Generated 2026-12-03T11:16:10Z by MintScope 1.0

## Verdict: EXTREME RISK - 28.1/100

The measurable factors are bad or unknown. There is no evidence here that supports trading it.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 2 pass, 1 warn, 4 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000857455 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $85,746 | CoinGecko market data |
| 24h volume | $2.71M | CoinGecko onchain pools |
| Pooled liquidity | $0.0000644409 | CoinGecko onchain pools |
| Pool age | 3.5 h | CoinGecko onchain pools |
| Top-10 holder share | 98.19% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$0 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=6.444089513e-05`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=6.444089513e-05`, `market_cap_usd=None`

Sources: s2

### [WARN] Volume against liquidity (weight 0.10)

24h volume is 42129327782.7x the pooled liquidity, a level that often means wash or incentive-driven churn rather than steady demand.

Inputs used: `volume_24h_usd=2714851.59354014`, `liquidity_usd=6.444089513e-05`, `volume_to_liquidity=42129327782.665`

Sources: s2

### [FAIL] Holder concentration (weight 0.16)

The ten largest accounts hold 98.2% of supply; a single seller can clear the book.

Inputs used: `top10_share_pct=98.19`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 3.5h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T07:45:13Z`, `age_hours=3.5`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 100.0% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=6.444089513e-05`, `estimated_impact_pct=100.0`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

No Token-2022 extensions that change transfer behaviour were found.

Inputs used: `program=spl-token`, `extensions=[]`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=85745.5240638368`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 98.19% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 9 program-held account(s) worth 1.05% of supply (bonding curve or AMM vault), leaving 1 wallet(s) holding 98.19%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/5Bro9mGn3jBbodCNaGQF6Cs8cjpw7q7bFM8izqstWV1X | 200 | 2026-12-03T11:16:09Z | `ba617c4e83b4aa79` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/5Bro9mGn3jBbodCNaGQF6Cs8cjpw7q7bFM8izqstWV1X/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T11:16:10Z | `ad034b343fa74f01` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:10Z | `9f0ad18412b7fe7a` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:10Z | `d4c9bd7178bc3e0a` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:10Z | `7811c7e77d2b7e87` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:10Z | `9472e2f6c034bf10` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._