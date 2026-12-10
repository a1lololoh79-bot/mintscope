# Chaotic Rocket (CHAROC) - MintScope audit

Mint `6jVGmu2k5mS3ptNmSExPw2ozDTdN9mhC5JshaAjBpump`  
Generated 2026-12-09T04:25:12Z by MintScope 1.0

## Verdict: EXTREME RISK - 32.5/100

The measurable factors are bad or unknown. There is no evidence here that supports trading it.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 0 warn, 4 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000025339 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $5,068 | CoinGecko market data |
| 24h volume | $10.7210 | CoinGecko onchain pools |
| Pooled liquidity | $1,989 | CoinGecko onchain pools |
| Pool age | 3.6 h | CoinGecko onchain pools |
| Top-10 holder share | 50.05% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1,989 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=1988.8441`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=1988.8441`, `market_cap_usd=None`

Sources: s2

### [FAIL] Volume against liquidity (weight 0.10)

24h volume is 0.005x the pooled liquidity: the market is effectively dormant.

Inputs used: `volume_24h_usd=10.7210048575`, `liquidity_usd=1988.8441`, `volume_to_liquidity=0.005`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 50.0% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=50.05`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 3.6h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-09T00:47:08Z`, `age_hours=3.6`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 33.5% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=1988.8441`, `estimated_impact_pct=33.46`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=5067.7054961139`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 50.05% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 1 program-held account(s) worth 49.95% of supply (bonding curve or AMM vault), leaving 1 wallet(s) holding 50.05%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/6jVGmu2k5mS3ptNmSExPw2ozDTdN9mhC5JshaAjBpump | 200 | 2026-12-09T04:25:10Z | `10ea97c332fb6e7c` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/6jVGmu2k5mS3ptNmSExPw2ozDTdN9mhC5JshaAjBpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-09T04:25:11Z | `6363aaf0b78c1880` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-09T04:25:11Z | `8ba3f5d62f855b0b` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-09T04:25:11Z | `b4437fd043ac74dd` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-09T04:25:12Z | `135ceb3d5d4dec91` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-09T04:25:12Z | `ac9373406fbe1e1a` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._