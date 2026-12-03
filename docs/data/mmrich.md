# makemerich (mmrich) - MintScope audit

Mint `CTJM4EVaHgU12CE1rGGxtqSvnNU8x8MTU7NN4mb1pump`  
Generated 2026-12-03T09:18:24Z by MintScope 1.0

## Verdict: HIGH RISK - 50.7/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 2 warn, 2 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000141 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $28,200 | CoinGecko market data |
| 24h volume | $385.3563 | CoinGecko onchain pools |
| Pooled liquidity | $11,051 | CoinGecko onchain pools |
| Pool age | 1.6 h | CoinGecko onchain pools |
| Top-10 holder share | 100.00% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [WARN] Trading liquidity (weight 0.20)

$11,051 of pooled liquidity is under the $25,000 floor.

Inputs used: `liquidity_usd=11050.9198`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=11050.9198`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 0.03x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=385.356334073`, `liquidity_usd=11050.9198`, `volume_to_liquidity=0.035`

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

The main pool is 1.6h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T07:45:06Z`, `age_hours=1.6`, `floor_hours=72.0`

Sources: s2

### [WARN] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 8.3% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=11050.9198`, `estimated_impact_pct=8.3`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=28199.997557847`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/CTJM4EVaHgU12CE1rGGxtqSvnNU8x8MTU7NN4mb1pump | 200 | 2026-12-03T09:18:23Z | `87f502b91407dcf8` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/CTJM4EVaHgU12CE1rGGxtqSvnNU8x8MTU7NN4mb1pump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T09:18:23Z | `d567087daeeab8f7` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T09:18:24Z | `4225845b64f11367` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T09:18:24Z | `c9af0633ddc71166` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._