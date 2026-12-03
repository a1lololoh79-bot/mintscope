# Mayhem Boost (BOO) - MintScope audit

Mint `G6kbWT3CGLRFFyxvPKf5tELfkfHtufXacgjTiLdfpump`  
Generated 2026-12-03T11:16:24Z by MintScope 1.0

## Verdict: HIGH RISK - 45.3/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 1 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000000018 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $3.6223 | CoinGecko market data |
| 24h volume | $379.1982 | CoinGecko onchain pools |
| Pooled liquidity | $2.6336 | CoinGecko onchain pools |
| Pool age | 14.0 h | CoinGecko onchain pools |
| Top-10 holder share | 14.00% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$3 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=2.6336`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=2.6336`, `market_cap_usd=None`

Sources: s2

### [WARN] Volume against liquidity (weight 0.10)

24h volume is 144.0x the pooled liquidity, a level that often means wash or incentive-driven churn rather than steady demand.

Inputs used: `volume_24h_usd=379.1982433117`, `liquidity_usd=2.6336`, `volume_to_liquidity=143.985`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 14.0% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=14.0`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 14.0h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-02T21:15:14Z`, `age_hours=14.0`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 99.7% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=2.6336`, `estimated_impact_pct=99.74`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=3.6222902335`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- Holder concentration excludes 1 program-held account(s) worth 86.00% of supply (bonding curve or AMM vault), leaving 5 wallet(s) holding 14.00%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/G6kbWT3CGLRFFyxvPKf5tELfkfHtufXacgjTiLdfpump | 200 | 2026-12-03T11:16:23Z | `b807237baad8d6a5` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/G6kbWT3CGLRFFyxvPKf5tELfkfHtufXacgjTiLdfpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T11:16:23Z | `9736c73bd9c281a1` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:23Z | `668d534bcf18fe1b` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:24Z | `7a1ccbae838fb3a3` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:24Z | `c1b2e2b32d605def` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:24Z | `30f5ed6688284bb0` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._