# Haaland Hair (HALH) - MintScope audit

Mint `G6m86R9qAS72HDZRYHDNjX2ori7sL4Vq6Xh38uaUpump`  
Generated 2026-12-03T11:16:49Z by MintScope 1.0

## Verdict: HIGH RISK - 46.6/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 4 pass, 0 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000000391 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $78.2016 | CoinGecko market data |
| 24h volume | $262.1168 | CoinGecko onchain pools |
| Pooled liquidity | $33.6649 | CoinGecko onchain pools |
| Pool age | 9.8 h | CoinGecko onchain pools |
| Top-10 holder share | 42.18% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$34 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=33.6649`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=33.6649`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 7.79x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=262.116792146`, `liquidity_usd=33.6649`, `volume_to_liquidity=7.786`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 42.2% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=42.18`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 9.8h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T01:30:57Z`, `age_hours=9.8`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 96.7% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=33.6649`, `estimated_impact_pct=96.74`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=78.2015548741`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 42.18% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 1 program-held account(s) worth 57.82% of supply (bonding curve or AMM vault), leaving 4 wallet(s) holding 42.18%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/G6m86R9qAS72HDZRYHDNjX2ori7sL4Vq6Xh38uaUpump | 200 | 2026-12-03T11:16:48Z | `0da7c8e97703d8ca` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/G6m86R9qAS72HDZRYHDNjX2ori7sL4Vq6Xh38uaUpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T11:16:48Z | `516ad1c145bc984b` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:49Z | `6449909dada4c3d2` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:49Z | `3c1d1f497b4e9193` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:49Z | `61aa63e7960029de` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:49Z | `d1ed4914555a368d` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._