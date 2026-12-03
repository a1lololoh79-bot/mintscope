# Monkey (monkey) - MintScope audit

Mint `87h6oUARGVzsAjkuRqApQejtXLeiV9gU7qnCSdMfpump`  
Generated 2026-12-03T18:36:29Z by MintScope 1.0

## Verdict: HIGH RISK - 44.7/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 4 pass, 0 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.000001504 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $3,008 | CoinGecko market data |
| 24h volume | $497.3062 | CoinGecko onchain pools |
| Pooled liquidity | $1,394 | CoinGecko onchain pools |
| Pool age | 0.5 h | CoinGecko onchain pools |
| Top-10 holder share | 51.45% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1,394 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=1394.3447`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=1394.3447`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 0.36x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=497.306194166`, `liquidity_usd=1394.3447`, `volume_to_liquidity=0.357`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 51.5% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=51.45`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 0.5h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T18:04:22Z`, `age_hours=0.5`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 41.8% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=1394.3447`, `estimated_impact_pct=41.77`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=3007.9060184772`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 51.45% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 1 program-held account(s) worth 48.55% of supply (bonding curve or AMM vault), leaving 3 wallet(s) holding 51.45%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/87h6oUARGVzsAjkuRqApQejtXLeiV9gU7qnCSdMfpump | 200 | 2026-12-03T18:36:28Z | `d5af73124e0c4611` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/87h6oUARGVzsAjkuRqApQejtXLeiV9gU7qnCSdMfpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T18:36:28Z | `0867948495a0f002` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T18:36:29Z | `5085573e322511ac` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T18:36:29Z | `684449f6a0700036` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T18:36:29Z | `6e95a301dce9dc6c` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T18:36:29Z | `b8eb764013eb63f3` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._