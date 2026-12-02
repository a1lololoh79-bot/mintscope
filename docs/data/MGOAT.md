# MoonGoat (MGOAT) - MintScope audit

Mint `2RPGGbQ7ckTi7LbFJMuXewHXSNQFrnirFXNNkz9qpump`  
Generated 2026-12-02T19:17:40Z by MintScope 1.0

## Verdict: HIGH RISK - 44.6/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 1 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000003667 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | not published | CoinGecko market data |
| 24h volume | $1,129 | CoinGecko onchain pools |
| Pooled liquidity | $307.7252 | CoinGecko onchain pools |
| Pool age | 1.2 h | CoinGecko onchain pools |
| Top-10 holder share | 52.04% | rugcheck-fallback |
| Holder accounts | 3 | rugcheck-fallback |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$308 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=307.7252`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=307.7252`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 3.67x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=1128.6562163142`, `liquidity_usd=307.7252`, `volume_to_liquidity=3.668`

Sources: s2

### [WARN] Holder concentration (weight 0.16)

The ten largest accounts hold 52.0% of supply, under the 60% ceiling. Note: this reading is third-party (RugCheck), not MintScope's own chain read, so it is capped at warn rather than pass.

Inputs used: `top10_share_pct=52.04`, `ceiling_pct=60.0`

Sources: s4

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3

### [FAIL] Pool age (weight 0.08)

The main pool is 1.2h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-02T18:02:46Z`, `age_hours=1.2`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 76.5% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=307.7252`, `estimated_impact_pct=76.47`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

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
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/2RPGGbQ7ckTi7LbFJMuXewHXSNQFrnirFXNNkz9qpump | 200 | 2026-12-02T19:17:34Z | `d44109cf495df8fa` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/2RPGGbQ7ckTi7LbFJMuXewHXSNQFrnirFXNNkz9qpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-02T19:17:34Z | `1fac99359d77aaad` |
| s3 | solana-rpc | https://api.mainnet-beta.solana.com | 200 | 2026-12-02T19:17:35Z | `3917ebfd672e2a63` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._