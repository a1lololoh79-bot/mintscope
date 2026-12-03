# GLOVA (GLV) - MintScope audit

Mint `2J5vpdtaPyGqHcu7Ywiyr9rXsNS7LvirHmUjHB4Dpump`  
Generated 2026-12-03T13:26:37Z by MintScope 1.0

## Verdict: HIGH RISK - 43.0/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 4 pass, 0 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000000997 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $199.3272 | CoinGecko market data |
| 24h volume | $505.9586 | CoinGecko onchain pools |
| Pooled liquidity | $58.1915 | CoinGecko onchain pools |
| Pool age | 1.6 h | CoinGecko onchain pools |
| Top-10 holder share | 59.90% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$58 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=58.1915`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=58.1915`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 8.69x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=505.958627206`, `liquidity_usd=58.1915`, `volume_to_liquidity=8.695`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 59.9% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=59.9`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 1.6h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T11:51:28Z`, `age_hours=1.6`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 94.5% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=58.1915`, `estimated_impact_pct=94.5`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=199.3272487707`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 59.90% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 1 program-held account(s) worth 40.10% of supply (bonding curve or AMM vault), leaving 2 wallet(s) holding 59.90%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/2J5vpdtaPyGqHcu7Ywiyr9rXsNS7LvirHmUjHB4Dpump | 200 | 2026-12-03T13:26:35Z | `c23735a2b36a13fb` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/2J5vpdtaPyGqHcu7Ywiyr9rXsNS7LvirHmUjHB4Dpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T13:26:36Z | `d63830e117becd27` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T13:26:36Z | `8d9b9d533570f462` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T13:26:36Z | `d4405853eca03ba2` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T13:26:36Z | `7fefc31eabc9f36b` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T13:26:37Z | `22adc767c0a103a6` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._