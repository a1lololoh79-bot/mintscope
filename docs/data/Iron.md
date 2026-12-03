# Iron Reboot (Iron) - MintScope audit

Mint `DynjNWt58v23nXNRM3emxfrAXzAbt7pQvg42P2HeBAGS`  
Generated 2026-12-03T12:24:38Z by MintScope 1.0

## Verdict: EXTREME RISK - 28.1/100

The measurable factors are bad or unknown. There is no evidence here that supports trading it.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 2 pass, 1 warn, 4 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000134011 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $8.0406 | CoinGecko market data |
| 24h volume | $19.4483 | CoinGecko onchain pools |
| Pooled liquidity | $0.0000202326 | CoinGecko onchain pools |
| Pool age | 0.6 h | CoinGecko onchain pools |
| Top-10 holder share | 99.85% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$0 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=2.02325948182443e-05`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=2.02325948182443e-05`, `market_cap_usd=None`

Sources: s2

### [WARN] Volume against liquidity (weight 0.10)

24h volume is 961235.5x the pooled liquidity, a level that often means wash or incentive-driven churn rather than steady demand.

Inputs used: `volume_24h_usd=19.4482879899`, `liquidity_usd=2.02325948182443e-05`, `volume_to_liquidity=961235.48`

Sources: s2

### [FAIL] Holder concentration (weight 0.16)

The ten largest accounts hold 99.8% of supply; a single seller can clear the book.

Inputs used: `top10_share_pct=99.85`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 0.6h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T11:51:31Z`, `age_hours=0.6`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 100.0% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=2.02325948182443e-05`, `estimated_impact_pct=100.0`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=8.0406332925`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 99.78% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 4 program-held account(s) worth 0.15% of supply (bonding curve or AMM vault), leaving 6 wallet(s) holding 99.85%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DynjNWt58v23nXNRM3emxfrAXzAbt7pQvg42P2HeBAGS | 200 | 2026-12-03T12:24:37Z | `53f6e62cdcf0e586` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DynjNWt58v23nXNRM3emxfrAXzAbt7pQvg42P2HeBAGS/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T12:24:38Z | `4ecfdddbc909632a` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T12:24:38Z | `cce4caa32e3b44ab` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T12:24:38Z | `c06f29f2241a5c0c` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T12:24:38Z | `ec420a366b0a7ba5` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T12:24:38Z | `9ee2526ee03d0b27` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._