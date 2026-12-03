# JEREMY ALAN JONES (HANS) - MintScope audit

Mint `3KrvrovE6uQDvYhpaWPDszjVVMKwAKRFhMbvdMEbpump`  
Generated 2026-12-03T11:16:52Z by MintScope 1.0

## Verdict: HIGH RISK - 45.4/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 4 pass, 0 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000000365 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $72.9639 | CoinGecko market data |
| 24h volume | $139.7924 | CoinGecko onchain pools |
| Pooled liquidity | $29.3034 | CoinGecko onchain pools |
| Pool age | 11.9 h | CoinGecko onchain pools |
| Top-10 holder share | 47.95% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$29 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=29.3034`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=29.3034`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 4.77x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=139.7923953548`, `liquidity_usd=29.3034`, `volume_to_liquidity=4.771`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 48.0% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=47.95`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 11.9h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-02T23:21:42Z`, `age_hours=11.9`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 97.2% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=29.3034`, `estimated_impact_pct=97.15`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=72.9638980744`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 47.95% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 1 program-held account(s) worth 52.05% of supply (bonding curve or AMM vault), leaving 2 wallet(s) holding 47.95%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/3KrvrovE6uQDvYhpaWPDszjVVMKwAKRFhMbvdMEbpump | 200 | 2026-12-03T11:16:51Z | `199b7a239939852f` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/3KrvrovE6uQDvYhpaWPDszjVVMKwAKRFhMbvdMEbpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T11:16:51Z | `312d9439a545f350` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:51Z | `a7f6c6fe71e78769` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:52Z | `888df13931152912` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:52Z | `4d13870c744d4d23` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:16:52Z | `63bb83dcb3453007` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._