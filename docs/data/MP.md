# Mayhem PUMP (MP) - MintScope audit

Mint `8GATLYv7SP62XXAPCdDxQZntfXEz45cWAfVjgtKEpump`  
Generated 2026-12-02T18:36:28Z by MintScope 1.0

## Verdict: EXTREME RISK - 28.1/100

The measurable factors are bad or unknown. There is no evidence here that supports trading it.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 2 pass, 1 warn, 4 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000000018 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | not published | CoinGecko market data |
| 24h volume | $270.3655 | CoinGecko onchain pools |
| Pooled liquidity | $2.6991 | CoinGecko onchain pools |
| Pool age | 0.6 h | CoinGecko onchain pools |
| Top-10 holder share | 100.00% | rugcheck-fallback |
| Holder accounts | 12 | rugcheck-fallback |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$3 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=2.6991`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=2.6991`, `market_cap_usd=None`

Sources: s2

### [WARN] Volume against liquidity (weight 0.10)

24h volume is 100.2x the pooled liquidity, a level that often means wash or incentive-driven churn rather than steady demand.

Inputs used: `volume_24h_usd=270.3654758068`, `liquidity_usd=2.6991`, `volume_to_liquidity=100.169`

Sources: s2

### [FAIL] Holder concentration (weight 0.16)

The ten largest accounts hold 100.0% of supply; a single seller can clear the book.

Inputs used: `top10_share_pct=100.0`, `ceiling_pct=60.0`

Sources: s4

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3

### [FAIL] Pool age (weight 0.08)

The main pool is 0.6h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-02T18:02:50Z`, `age_hours=0.6`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 99.7% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=2.6991`, `estimated_impact_pct=99.73`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=None`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- Solana RPC note: https://solana-mainnet.g.alchemy.com/v2/demo HTTP 429; https://api.mainnet-beta.solana.com HTTP 429; https://solana-rpc.publicnode.com HTTP 403
- Holder concentration read from the RugCheck public report (source s4) because the free Solana RPC endpoints refused getTokenLargestAccounts. It is a third-party reading, labelled as such.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/8GATLYv7SP62XXAPCdDxQZntfXEz45cWAfVjgtKEpump | 200 | 2026-12-02T18:36:21Z | `6a1fd6ceb033df7f` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/8GATLYv7SP62XXAPCdDxQZntfXEz45cWAfVjgtKEpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-02T18:36:22Z | `d4c6abe517672d5b` |
| s3 | solana-rpc | https://api.mainnet-beta.solana.com | 200 | 2026-12-02T18:36:23Z | `3396d7c4a91cd28f` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._