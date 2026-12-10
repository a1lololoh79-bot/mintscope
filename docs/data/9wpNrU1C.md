# HE ALREADY POST CA HIS ON LIVE (Juanma) - MintScope audit

Mint `9wpNrU1CUZZG5mZsTMpUCoGBLcsSiwuDXmD7GFDnpump`  
Generated 2026-12-10T05:43:29Z by MintScope 1.0

## Verdict: EXTREME RISK - 28.1/100

The measurable factors are bad or unknown. There is no evidence here that supports trading it.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap, concentration

Checks: 2 pass, 0 warn, 4 fail, 3 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000017018 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $1,702 | CoinGecko market data |
| 24h volume | $0.0060865856 | CoinGecko onchain pools |
| Pooled liquidity | $1,351 | CoinGecko onchain pools |
| Pool age | 3.6 h | CoinGecko onchain pools |
| Top-10 holder share | not published | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1,351 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=1350.8274`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=1350.8274`, `market_cap_usd=None`

Sources: s2

### [FAIL] Volume against liquidity (weight 0.10)

24h volume is 0.000x the pooled liquidity: the market is effectively dormant.

Inputs used: `volume_24h_usd=0.006086585622`, `liquidity_usd=1350.8274`, `volume_to_liquidity=0.0`

Sources: s2

### [UNKNOWN] Holder concentration (weight 0.16)

Wallet concentration could not be measured - the largest balances were unreadable or sat entirely in pool custody - so it is unverified.

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 3.6h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-10T02:06:29Z`, `age_hours=3.6`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 42.5% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=1350.8274`, `estimated_impact_pct=42.54`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=1701.7537495811`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- No wallet among the 1 largest accounts holds any supply; 100.00% sits in program custody (bonding curve or AMM vault), so wallet concentration cannot be measured yet.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/9wpNrU1CUZZG5mZsTMpUCoGBLcsSiwuDXmD7GFDnpump | 200 | 2026-12-10T05:43:28Z | `a878f2d8371b272e` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/9wpNrU1CUZZG5mZsTMpUCoGBLcsSiwuDXmD7GFDnpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-10T05:43:28Z | `1eb6d570968da956` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T05:43:29Z | `521d392e3fc67f2a` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T05:43:29Z | `61f3912be393d6da` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T05:43:29Z | `6e9d7004c7cff3ed` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-10T05:43:29Z | `5392b5cb3a2a42e1` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._