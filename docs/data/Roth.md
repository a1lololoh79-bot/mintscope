# RothSol (Roth) - MintScope audit

Mint `p5gnzV4jjhfA5AG2vnHxdjo7z4QdFwNfMQonWmxuKFk`  
Generated 2026-12-07T18:05:44Z by MintScope 1.0

## Verdict: HIGH RISK - 45.5/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 1 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0001093268 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $109,327 | CoinGecko market data |
| 24h volume | $84,589 | CoinGecko onchain pools |
| Pooled liquidity | $0.006 | CoinGecko onchain pools |
| Pool age | 3.6 h | CoinGecko onchain pools |
| Top-10 holder share | 13.17% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$0 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=0.006`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=0.006`, `market_cap_usd=None`

Sources: s2

### [WARN] Volume against liquidity (weight 0.10)

24h volume is 14098180.8x the pooled liquidity, a level that often means wash or incentive-driven churn rather than steady demand.

Inputs used: `volume_24h_usd=84589.0850667226`, `liquidity_usd=0.006`, `volume_to_liquidity=14098180.844`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 13.2% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=13.17`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 3.6h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-07T14:27:18Z`, `age_hours=3.6`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 100.0% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=0.006`, `estimated_impact_pct=100.0`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=109326.762904681`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- Holder concentration excludes 4 program-held account(s) worth 86.82% of supply (bonding curve or AMM vault), leaving 6 wallet(s) holding 13.17%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/p5gnzV4jjhfA5AG2vnHxdjo7z4QdFwNfMQonWmxuKFk | 200 | 2026-12-07T18:05:43Z | `7ba4b1a04e98f0f5` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/p5gnzV4jjhfA5AG2vnHxdjo7z4QdFwNfMQonWmxuKFk/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-07T18:05:43Z | `b845707821e89cbc` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-07T18:05:44Z | `5bdbdb420e61e2b0` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-07T18:05:44Z | `3f6cceb67d501fca` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-07T18:05:44Z | `d280a98f721fc683` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-07T18:05:44Z | `49a61978a1fd36ab` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._