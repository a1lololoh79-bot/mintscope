# Donald Trump (TRUMP) - MintScope audit

Mint `21WLK7SEKEmq2Z9vhBTZeNbSVaFoLgPtPgUebPRiAwpd`  
Generated 2026-12-03T16:32:45Z by MintScope 1.0

## Verdict: HIGH RISK - 43.8/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap, concentration

Checks: 3 pass, 0 warn, 3 fail, 3 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000020316 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $2,032 | CoinGecko market data |
| 24h volume | $269.2190 | CoinGecko onchain pools |
| Pooled liquidity | $1,624 | CoinGecko onchain pools |
| Pool age | 0.5 h | CoinGecko onchain pools |
| Top-10 holder share | not published | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1,624 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=1624.0027`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=1624.0027`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 0.17x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=269.2190407722`, `liquidity_usd=1624.0027`, `volume_to_liquidity=0.166`

Sources: s2

### [UNKNOWN] Holder concentration (weight 0.16)

Largest-account balances could not be read from the chain, so concentration is unverified.

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 0.5h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T16:00:31Z`, `age_hours=0.5`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 38.1% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=1624.0027`, `estimated_impact_pct=38.11`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=2031.5580315768`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- All 1 largest accounts are program custody (100.00% of supply), so wallet concentration cannot be measured yet.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/21WLK7SEKEmq2Z9vhBTZeNbSVaFoLgPtPgUebPRiAwpd | 200 | 2026-12-03T16:32:44Z | `e06a600f12c88fbe` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/21WLK7SEKEmq2Z9vhBTZeNbSVaFoLgPtPgUebPRiAwpd/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T16:32:44Z | `99055646807560d7` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T16:32:45Z | `2470b5ed4656c120` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T16:32:45Z | `5d5d01fafa13c6aa` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T16:32:45Z | `32fc034ddde58c9d` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T16:32:45Z | `34c9ecdd048fb6d3` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._