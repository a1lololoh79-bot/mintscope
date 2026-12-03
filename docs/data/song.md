# song coin (song) - MintScope audit

Mint `4QqmAwoaLhknbktjV78Qqx4KBHNd4B3MwkAndq9Tpump`  
Generated 2026-12-03T11:18:03Z by MintScope 1.0

## Verdict: EXTREME RISK - 39.5/100

The measurable factors are bad or unknown. There is no evidence here that supports trading it.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 1 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000000433 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $86.6575 | CoinGecko market data |
| 24h volume | $1,742 | CoinGecko onchain pools |
| Pooled liquidity | $38.6806 | CoinGecko onchain pools |
| Pool age | 3.5 h | CoinGecko onchain pools |
| Top-10 holder share | 43.27% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$39 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=38.6806`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=38.6806`, `market_cap_usd=None`

Sources: s2

### [WARN] Volume against liquidity (weight 0.10)

24h volume is 45.0x the pooled liquidity, a level that often means wash or incentive-driven churn rather than steady demand.

Inputs used: `volume_24h_usd=1742.3459648735`, `liquidity_usd=38.6806`, `volume_to_liquidity=45.044`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 43.3% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=43.27`, `ceiling_pct=60.0`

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

A $1,000 sell would move the price about 96.3% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=38.6806`, `estimated_impact_pct=96.28`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=86.6574610312`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 43.27% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 1 program-held account(s) worth 56.73% of supply (bonding curve or AMM vault), leaving 2 wallet(s) holding 43.27%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/4QqmAwoaLhknbktjV78Qqx4KBHNd4B3MwkAndq9Tpump | 200 | 2026-12-03T11:18:02Z | `31a62f855a7fb7fd` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/4QqmAwoaLhknbktjV78Qqx4KBHNd4B3MwkAndq9Tpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T11:18:03Z | `f55708dafe6d2cb0` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:18:03Z | `d5764d8e09ab1edf` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:18:03Z | `638ff31a2bf09413` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:18:03Z | `f36ed4cd2bdc8925` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:18:03Z | `a5edfcce1d8038e0` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._