# PUMP (PUMP) - MintScope audit

Mint `DmQC86eMKTRd6nY8c5KuFN5WM1JHG6SinTPJkvkVpump`  
Generated 2026-12-03T11:17:15Z by MintScope 1.0

## Verdict: HIGH RISK - 44.7/100

Multiple factors are weak or unverifiable. Treat the token as speculative.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 4 pass, 0 warn, 3 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.000001625 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $3,250 | CoinGecko market data |
| 24h volume | $450.0499 | CoinGecko onchain pools |
| Pooled liquidity | $1,111 | CoinGecko onchain pools |
| Pool age | 16.1 h | CoinGecko onchain pools |
| Top-10 holder share | 51.30% | solana-rpc |
| Holder accounts | not published | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1,111 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=1111.3987`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=1111.3987`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 0.40x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=450.0498661071`, `liquidity_usd=1111.3987`, `volume_to_liquidity=0.405`

Sources: s2

### [PASS] Holder concentration (weight 0.16)

The ten largest accounts hold 51.3% of supply, under the 60% ceiling.

Inputs used: `top10_share_pct=51.3`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 16.1h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-02T19:09:54Z`, `age_hours=16.1`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 47.4% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=1111.3987`, `estimated_impact_pct=47.36`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=3249.9840030558`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- One wallet holds 51.30% of supply. Pool vaults are often system-owned too, so this may be liquidity custody rather than an insider. Treat it as unconfirmed until the owner is identified.
- Holder concentration excludes 1 program-held account(s) worth 48.70% of supply (bonding curve or AMM vault), leaving 1 wallet(s) holding 51.30%.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DmQC86eMKTRd6nY8c5KuFN5WM1JHG6SinTPJkvkVpump | 200 | 2026-12-03T11:17:14Z | `e6027ab43d24056d` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DmQC86eMKTRd6nY8c5KuFN5WM1JHG6SinTPJkvkVpump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T11:17:14Z | `2e83d2be318b7675` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:17:14Z | `19679d5c22327d90` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:17:15Z | `d7cc8e2f87536183` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:17:15Z | `de7cc1a5aed91a3f` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:17:15Z | `129a05e44fede534` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._