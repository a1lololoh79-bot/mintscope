# Asian Lives Matter (ALM) - MintScope audit

Mint `Bp5KFBmCCPALrG5ogxq4obDGt5XnPUgB13yJjW4rztNK`  
Generated 2026-12-06T04:59:38Z by MintScope 1.0

## Verdict: EXTREME RISK - 35.0/100

The measurable factors are bad or unknown. There is no evidence here that supports trading it.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 0 warn, 4 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0015505631 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $1.55M | CoinGecko market data |
| 24h volume | $5.5764 | CoinGecko onchain pools |
| Pooled liquidity | $0.8820 | CoinGecko onchain pools |
| Pool age | 1.6 h | CoinGecko onchain pools |
| Top-10 holder share | 92.51% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=0.882`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=0.882`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 6.32x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=5.5764492507`, `liquidity_usd=0.882`, `volume_to_liquidity=6.323`

Sources: s2

### [FAIL] Holder concentration (weight 0.16)

The ten largest accounts hold 92.5% of supply; a single seller can clear the book.

Inputs used: `top10_share_pct=92.51`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 1.6h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-06T03:25:40Z`, `age_hours=1.6`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 99.9% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=0.882`, `estimated_impact_pct=99.91`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=1550563.08516388`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 80.05% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 0 program-held account(s) worth 0.00% of supply (bonding curve or AMM vault), leaving 10 wallet(s) holding 92.51%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/Bp5KFBmCCPALrG5ogxq4obDGt5XnPUgB13yJjW4rztNK | 200 | 2026-12-06T04:59:36Z | `cb0c094e74a87d2e` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/Bp5KFBmCCPALrG5ogxq4obDGt5XnPUgB13yJjW4rztNK/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-06T04:59:37Z | `1cd98df6c0887207` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-06T04:59:37Z | `871e9935e9224322` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-06T04:59:37Z | `1d174f9b2c29f80d` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-06T04:59:37Z | `abb99199ac9ef48a` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-06T04:59:38Z | `da6a06f97b37b3a4` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._