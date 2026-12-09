# $CHIMPSHOT (CHIMP) - MintScope audit

Mint `GyjhpDPGKw1tt5xFFNeuoAxe2yTL353KAQL5wrhzpump`  
Generated 2026-12-08T14:13:38Z by MintScope 1.0

## Verdict: HIGH RISK - 53.7/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 1 warn, 2 fail, 3 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000000033 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $6.6489 | CoinGecko market data |
| 24h volume | $0 | CoinGecko onchain pools |
| Pooled liquidity | $2.9589 | CoinGecko onchain pools |
| Pool age | 56.7 h | CoinGecko onchain pools |
| Top-10 holder share | 0.00% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$3 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=2.9589`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=2.9589`, `market_cap_usd=None`

Sources: s2

### [UNKNOWN] Volume against liquidity (weight 0.10)

24h volume or reserves missing; turnover cannot be computed.

Inputs used: `volume_24h_usd=0.0`, `liquidity_usd=2.9589`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 0.0% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=0.0`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [WARN] Pool age (weight 0.08)

The main pool is 56.7h old, under the 72h floor.

Inputs used: `pool_created_at=2026-12-06T05:30:11Z`, `age_hours=56.7`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 99.7% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=2.9589`, `estimated_impact_pct=99.7`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=6.648861982`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- Holder concentration excludes 1 program-held account(s) worth 100.00% of supply (bonding curve or AMM vault), leaving 1 wallet(s) holding 0.00%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/GyjhpDPGKw1tt5xFFNeuoAxe2yTL353KAQL5wrhzpump | 200 | 2026-12-08T14:13:37Z | `a10abb06228cc7a6` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/GyjhpDPGKw1tt5xFFNeuoAxe2yTL353KAQL5wrhzpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-08T14:13:37Z | `d9ed5a3942eee76b` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-08T14:13:37Z | `b2770f6a95477dc5` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-08T14:13:38Z | `b1b49d6c63d0686a` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-08T14:13:38Z | `0aaa668ed65b03e0` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-08T14:13:38Z | `17619084f5caa748` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._