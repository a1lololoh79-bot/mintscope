# the coin (CLAUDIA) - MintScope audit

Mint `DiqkpHF5vPeKkxNNX1tDeufzfRaiXRetJ12Y6KYVZ7L2`  
Generated 2026-12-03T11:19:47Z by MintScope 1.0

## Verdict: EXTREME RISK - 28.1/100

The measurable factors are bad or unknown. There is no evidence here that supports trading it.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap, concentration

Checks: 2 pass, 0 warn, 4 fail, 3 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000020195 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $2,019 | CoinGecko market data |
| 24h volume | $7.1222 | CoinGecko onchain pools |
| Pooled liquidity | $1,435 | CoinGecko onchain pools |
| Pool age | 17.3 h | CoinGecko onchain pools |
| Top-10 holder share | not published | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1,435 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=1434.9442`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=1434.9442`, `market_cap_usd=None`

Sources: s2

### [FAIL] Volume against liquidity (weight 0.10)

24h volume is 0.005x the pooled liquidity: the market is effectively dormant.

Inputs used: `volume_24h_usd=7.1221621773`, `liquidity_usd=1434.9442`, `volume_to_liquidity=0.005`

Sources: s2

### [UNKNOWN] Holder concentration (weight 0.16)

Largest-account balances could not be read from the chain, so concentration is unverified.

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 17.3h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-02T18:02:47Z`, `age_hours=17.3`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 41.1% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=1434.9442`, `estimated_impact_pct=41.07`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=2019.494831`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- All 1 largest accounts are program custody (100.00% of supply), so wallet concentration cannot be measured yet.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DiqkpHF5vPeKkxNNX1tDeufzfRaiXRetJ12Y6KYVZ7L2 | 200 | 2026-12-03T11:19:46Z | `7ad014207eeb466c` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DiqkpHF5vPeKkxNNX1tDeufzfRaiXRetJ12Y6KYVZ7L2/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T11:19:46Z | `c36b617591bb703e` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:19:46Z | `7adb494a06625af4` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:19:47Z | `88efd89654ceb832` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:19:47Z | `df9c5c4324869932` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:19:47Z | `79baf06dd213b933` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._