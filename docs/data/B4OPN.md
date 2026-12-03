# premarket coyote (B4OPN) - MintScope audit

Mint `FdNJeLZFqTxUrZkNHW5FFkZXQk3ajwMMxcTnTH5Qpump`  
Generated 2026-12-03T18:36:38Z by MintScope 1.0

## Verdict: HIGH RISK - 55.0/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 4 pass, 2 warn, 1 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000135317 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $27,063 | CoinGecko market data |
| 24h volume | $1,515 | CoinGecko onchain pools |
| Pooled liquidity | $9,969 | CoinGecko onchain pools |
| Pool age | 0.5 h | CoinGecko onchain pools |
| Top-10 holder share | 52.34% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [WARN] Trading liquidity (weight 0.20)

$9,969 of pooled liquidity is under the $25,000 floor.

Inputs used: `liquidity_usd=9969.1383`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=9969.1383`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 0.15x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=1514.9146771183`, `liquidity_usd=9969.1383`, `volume_to_liquidity=0.152`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 52.3% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=52.34`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 0.5h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-03T18:04:22Z`, `age_hours=0.5`, `floor_hours=72.0`

Sources: s2

### [WARN] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 9.1% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=9969.1383`, `estimated_impact_pct=9.12`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=27063.4426458452`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 52.30% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 1 program-held account(s) worth 47.66% of supply (bonding curve or AMM vault), leaving 8 wallet(s) holding 52.34%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/FdNJeLZFqTxUrZkNHW5FFkZXQk3ajwMMxcTnTH5Qpump | 200 | 2026-12-03T18:36:37Z | `597fecc52720e8f2` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/FdNJeLZFqTxUrZkNHW5FFkZXQk3ajwMMxcTnTH5Qpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T18:36:38Z | `43649de57577f84c` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T18:36:38Z | `adab123f8e6e0639` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T18:36:38Z | `a64d6f78f8d5730c` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T18:36:38Z | `6a4b662ee9a0998f` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T18:36:38Z | `86206d444747acaa` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._