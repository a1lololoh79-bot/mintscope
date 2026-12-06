# Snowball (SNOWBALL) - MintScope audit

Mint `9TKbd3VFaMSXsEAicD9JVQWpWwAoLi4fSgWmZL2cpump`  
Generated 2026-12-05T03:40:40Z by MintScope 1.0

## Verdict: LOW RISK - 91.8/100

The measured risk factors are within normal bounds. This is a data verdict, not investment advice.

Checks: 9 pass, 0 warn, 0 fail, 0 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.00010927 | CoinGecko market data |
| Market cap | $105,903 | CoinGecko market data |
| FDV | $105,903 | CoinGecko market data |
| 24h volume | $79,836 | CoinGecko onchain pools |
| Pooled liquidity | $25,877 | CoinGecko onchain pools |
| Pool age | 225.3 h | CoinGecko onchain pools |
| Top-10 holder share | 18.71% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [PASS] Trading liquidity (weight 0.20)

$25,877 pooled, which clears the $25,000 floor.

Inputs used: `liquidity_usd=25877.4498`, `floor_usd=25000.0`

Sources: s3

### [PASS] Liquidity against market cap (weight 0.14)

Pooled liquidity is 24.44% of market cap.

Inputs used: `liquidity_usd=25877.4498`, `market_cap_usd=105903.0`, `liquidity_pct_of_mcap=24.435`

Sources: s3

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 3.09x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=79835.5467090171`, `liquidity_usd=25877.4498`, `volume_to_liquidity=3.085`

Sources: s3

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 18.7% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=18.71`, `ceiling_pct=60.0`

Sources: s4, s5, s6, s7

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s4, s5, s6, s7

### [PASS] Pool age (weight 0.08)

The main pool is 9.4 days old.

Inputs used: `pool_created_at=2026-11-25T18:22:09Z`, `age_hours=225.3`, `floor_hours=72.0`

Sources: s3

### [PASS] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 3.72% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=25877.4498`, `estimated_impact_pct=3.72`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s3

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s4, s5, s6, s7

### [PASS] Circulating supply against FDV (weight 0.06)

100.0% of FDV is circulating.

Inputs used: `market_cap_usd=105903.0`, `fdv_usd=105903.0`, `circulating_share_of_fdv=1.0`

Sources: s1

## What this audit could not read

- Holder concentration excludes 1 program-held account(s) worth 12.66% of supply (bonding curve or AMM vault), leaving 9 wallet(s) holding 18.71%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/coins/solana/contract/9TKbd3VFaMSXsEAicD9JVQWpWwAoLi4fSgWmZL2cpump | 200 | 2026-12-05T03:40:37Z | `15602bc1b45c70fd` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/9TKbd3VFaMSXsEAicD9JVQWpWwAoLi4fSgWmZL2cpump | 200 | 2026-12-05T03:40:38Z | `8dbfdc337d7fe0cf` |
| s3 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/9TKbd3VFaMSXsEAicD9JVQWpWwAoLi4fSgWmZL2cpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-05T03:40:38Z | `efdfbb8d136152d4` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-05T03:40:39Z | `9d147dae71acdf17` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-05T03:40:39Z | `7c7b57e91368c0b6` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-05T03:40:39Z | `12507dd69f30b082` |
| s7 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-05T03:40:40Z | `74804e22b8721c09` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._