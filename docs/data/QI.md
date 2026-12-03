# Quantum Inu (QI) - MintScope audit

Mint `3JsyxTyioeXeRU9HVAzjdnoNuM9Q5ungGDctnH5v3SzF`  
Generated 2026-12-03T07:23:19Z by MintScope 1.0

## Verdict: EXTREME RISK - 30.6/100

The measurable factors are bad or unknown. There is no evidence here that supports trading it.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 2 pass, 1 warn, 4 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000020444 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $2,044 | CoinGecko market data |
| 24h volume | $1,330 | CoinGecko onchain pools |
| Pooled liquidity | $2,396 | CoinGecko onchain pools |
| Pool age | 3.8 h | CoinGecko onchain pools |
| Top-10 holder share | 99.47% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$2,396 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=2395.75`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=2395.75`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 0.56x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=1330.1222971479`, `liquidity_usd=2395.75`, `volume_to_liquidity=0.555`

Sources: s2

### [FAIL] Holder concentration (weight 0.16)

The ten largest accounts hold 99.5% of supply; a single seller can clear the book.

Inputs used: `top10_share_pct=99.47`, `ceiling_pct=60.0`

Sources: s3, s4

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4

### [FAIL] Pool age (weight 0.08)

The main pool is 3.8h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T03:36:51Z`, `age_hours=3.8`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 29.4% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=2395.75`, `estimated_impact_pct=29.45`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [WARN] Token program extensions (weight 0.05)

Token-2022 extensions change how transfers behave: transferFeeConfig. Fees or hooks apply to every transfer.

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'transferFeeConfig', 'tokenMetadata']`

Sources: s3, s4

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=2044.4335235923`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/3JsyxTyioeXeRU9HVAzjdnoNuM9Q5ungGDctnH5v3SzF | 200 | 2026-12-03T07:23:18Z | `f9f91d5deefcd021` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/3JsyxTyioeXeRU9HVAzjdnoNuM9Q5ungGDctnH5v3SzF/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T07:23:18Z | `5f7316c3ae5fee5b` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T07:23:18Z | `93172d8282224d1b` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T07:23:19Z | `8039d3cbacf4a1fc` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._