# Gaberil (GABERIL) - MintScope audit

Mint `DsYy8rG5iHiB9Yk8i7FEzXprAmtHpwUBahgBtGh3b29Z`  
Generated 2026-12-10T00:34:10Z by MintScope 1.0

## Verdict: HIGH RISK - 50.7/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 2 warn, 2 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.000047745 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $47,745 | CoinGecko market data |
| 24h volume | $50,567 | CoinGecko onchain pools |
| Pooled liquidity | $14,448 | CoinGecko onchain pools |
| Pool age | 2.6 h | CoinGecko onchain pools |
| Top-10 holder share | 99.94% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [WARN] Trading liquidity (weight 0.20)

$14,448 of pooled liquidity is under the $25,000 floor.

Inputs used: `liquidity_usd=14448.3871`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=14448.3871`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 3.50x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=50567.3878119795`, `liquidity_usd=14448.3871`, `volume_to_liquidity=3.5`

Sources: s2

### [FAIL] Holder concentration (weight 0.16)

The ten largest accounts hold 99.9% of supply; a single seller can clear the book.

Inputs used: `top10_share_pct=99.94`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 2.6h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-09T21:58:52Z`, `age_hours=2.6`, `floor_hours=72.0`

Sources: s2

### [WARN] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 6.5% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=14448.3871`, `estimated_impact_pct=6.47`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=47744.5504177944`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 82.38% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 2 program-held account(s) worth 0.06% of supply (bonding curve or AMM vault), leaving 8 wallet(s) holding 99.94%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DsYy8rG5iHiB9Yk8i7FEzXprAmtHpwUBahgBtGh3b29Z | 200 | 2026-12-10T00:34:08Z | `e118820d570c3b36` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DsYy8rG5iHiB9Yk8i7FEzXprAmtHpwUBahgBtGh3b29Z/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-10T00:34:09Z | `3162da8bb74fa6e8` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T00:34:09Z | `24784af14ba07081` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T00:34:09Z | `144288d38cba711b` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T00:34:10Z | `b54fa373a69b7ea8` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T00:34:10Z | `fa7a549c4716dc58` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._