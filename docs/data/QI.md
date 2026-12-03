# Quantum Inu (QI) - MintScope audit

Mint `3JsyxTyioeXeRU9HVAzjdnoNuM9Q5ungGDctnH5v3SzF`  
Generated 2026-12-03T11:17:18Z by MintScope 1.0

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
| Pooled liquidity | $2,283 | CoinGecko onchain pools |
| Pool age | 7.7 h | CoinGecko onchain pools |
| Top-10 holder share | 99.47% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$2,283 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=2282.9181`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=2282.9181`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 0.58x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=1330.1222971479`, `liquidity_usd=2282.9181`, `volume_to_liquidity=0.583`

Sources: s2

### [FAIL] Holder concentration (weight 0.16)

The ten largest accounts hold 99.5% of supply; a single seller can clear the book.

Inputs used: `top10_share_pct=99.47`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 7.7h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T03:36:51Z`, `age_hours=7.7`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 30.5% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=2282.9181`, `estimated_impact_pct=30.46`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [WARN] Token program extensions (weight 0.05)

Token-2022 extensions change how transfers behave: transferFeeConfig. Fees or hooks apply to every transfer.

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'transferFeeConfig', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=2044.4335235923`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 99.47% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 0 program-held account(s) worth 0.00% of supply (bonding curve or AMM vault), leaving 10 wallet(s) holding 99.47%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/3JsyxTyioeXeRU9HVAzjdnoNuM9Q5ungGDctnH5v3SzF | 200 | 2026-12-03T11:17:16Z | `f9f91d5deefcd021` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/3JsyxTyioeXeRU9HVAzjdnoNuM9Q5ungGDctnH5v3SzF/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T11:17:17Z | `6e5c36f2bd58342e` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:17:17Z | `3ae36873fb0b8812` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:17:17Z | `42c3190eb9f5227e` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:17:18Z | `df1c808f5010e17e` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:17:18Z | `b1211915dbda1300` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._