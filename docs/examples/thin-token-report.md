# Loneliness (Lone) - MintScope audit

Mint `BBmi1yUqvg7YApesazaGWQMeUJGuQa7uBCZeuP63pump`  
Generated 2026-12-02T15:23:54Z by MintScope 1.0

## Verdict: HIGH RISK - 45.0/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 4 pass, 0 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000021971 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | not published | CoinGecko market data |
| 24h volume | $38.2529 | CoinGecko onchain pools |
| Pooled liquidity | $1,585 | CoinGecko onchain pools |
| Pool age | 0.0 h | CoinGecko onchain pools |
| Top-10 holder share | 50.06% | rugcheck-fallback |
| Holder accounts | 4 | rugcheck-fallback |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1,585 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=1585.36603502484`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=1585.36603502484`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 0.02x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=38.2529350747`, `liquidity_usd=1585.36603502484`, `volume_to_liquidity=0.024`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 50.1% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=50.06`, `ceiling_pct=60.0`

Sources: s4

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3

### [FAIL] Pool age (weight 0.08)

The main pool is 0.0h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-02T15:23:27Z`, `age_hours=0.0`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 38.7% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=1585.36603502484`, `estimated_impact_pct=38.68`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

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
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/BBmi1yUqvg7YApesazaGWQMeUJGuQa7uBCZeuP63pump | 200 | 2026-12-02T15:23:46Z | `9a802a1ae9464734` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/BBmi1yUqvg7YApesazaGWQMeUJGuQa7uBCZeuP63pump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-02T15:23:47Z | `24ecfe6d6d0e4c72` |
| s3 | solana-rpc | https://api.mainnet-beta.solana.com | 200 | 2026-12-02T15:23:48Z | `7a99ee8ce06f1adc` |
| s4 | rugcheck | https://api.rugcheck.xyz/v1/tokens/BBmi1yUqvg7YApesazaGWQMeUJGuQa7uBCZeuP63pump/report | 200 | 2026-12-02T15:23:54Z | `fd81d99431473d74` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._