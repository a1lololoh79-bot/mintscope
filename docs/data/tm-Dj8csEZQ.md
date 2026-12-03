# Trade Memes (™) - MintScope audit

Mint `Dj8csEZQ1SgzFN75AS49PdRtZQJhSsCNdevUJJpspump`  
Generated 2026-12-03T11:18:07Z by MintScope 1.0

## Verdict: EXTREME RISK - 35.0/100

The measurable factors are bad or unknown. There is no evidence here that supports trading it.

> Score capped at 55 because critical inputs are unverified: depth_vs_mcap

Checks: 3 pass, 0 warn, 4 fail, 2 unverified.

## Headline numbers

| Metric | Value | Source |
|---|---|---|
| Price | $0.0000020673 | CoinGecko market data |
| Market cap | not published | CoinGecko market data |
| FDV | $2,067 | CoinGecko market data |
| 24h volume | $709.3673 | CoinGecko onchain pools |
| Pooled liquidity | $1,771 | CoinGecko onchain pools |
| Pool age | 17.3 h | CoinGecko onchain pools |
| Top-10 holder share | 100.00% | solana-rpc |
| Holder accounts | 1 | solana-rpc |
| Mint authority | revoked | Solana RPC |
| Freeze authority | revoked | Solana RPC |

## Checks

### [FAIL] Trading liquidity (weight 0.20)

$1,771 of pooled liquidity is far below the $25,000 floor; ordinary sells will move the price.

Inputs used: `liquidity_usd=1771.346`, `floor_usd=25000.0`

Sources: s2

### [UNKNOWN] Liquidity against market cap (weight 0.14)

Liquidity or market cap missing, so relative depth cannot be computed.

Inputs used: `liquidity_usd=1771.346`, `market_cap_usd=None`

Sources: s2

### [PASS] Volume against liquidity (weight 0.10)

24h volume is 0.40x the pooled liquidity, inside the 0.01x-20x band.

Inputs used: `volume_24h_usd=709.3673119668`, `liquidity_usd=1771.346`, `volume_to_liquidity=0.4`

Sources: s2

### [FAIL] Holder concentration (weight 0.16)

The ten largest accounts hold 100.0% of supply; a single seller can clear the book.

Inputs used: `top10_share_pct=100.0`, `ceiling_pct=60.0`

Sources: s3, s4, s5, s6

### [PASS] Mint and freeze authority (weight 0.13)

Mint and freeze authorities are both revoked.

Inputs used: `mint_authority=None`, `freeze_authority=None`

Sources: s3, s4, s5, s6

### [FAIL] Pool age (weight 0.08)

The main pool is 17.3h old, well inside the 72h floor; there is no history to judge.

Inputs used: `pool_created_at=2026-12-02T18:02:45Z`, `age_hours=17.3`, `floor_hours=72.0`

Sources: s2

### [FAIL] Price impact on a probe trade (weight 0.08)

A $1,000 sell would move the price about 36.1% (estimate).

Inputs used: `trade_usd=1000.0`, `liquidity_usd=1771.346`, `estimated_impact_pct=36.08`, `method=constant product, x*y=k, one-sided trade against half the pool reserve`

Sources: s2

### [PASS] Token program extensions (weight 0.05)

Token-2022 extensions present but none of the transfer-altering kinds: metadataPointer, tokenMetadata

Inputs used: `program=spl-token-2022`, `extensions=['metadataPointer', 'tokenMetadata']`

Sources: s3, s4, s5, s6

### [UNKNOWN] Circulating supply against FDV (weight 0.06)

Market cap or FDV missing, so the unlocked share cannot be computed.

Inputs used: `market_cap_usd=None`, `fdv_usd=2067.3446970217`

Sources: s1

## What this audit could not read

- CoinGecko market data unavailable: HTTP 404: {"error":"coin not found"}
- All 1 largest accounts are program custody (100.00% of supply), so wallet concentration cannot be measured yet.
- Holder concentration read from the RugCheck public report (source s7) because the free Solana RPC endpoints refused getTokenLargestAccounts. It is a third-party reading, labelled as such.

## Source ledger

| id | kind | url | status | fetched_at | body sha256 (16) |
|---|---|---|---|---|---|
| s1 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/Dj8csEZQ1SgzFN75AS49PdRtZQJhSsCNdevUJJpspump | 200 | 2026-12-03T11:18:05Z | `59b0cb62f0beb068` |
| s2 | coingecko | https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/Dj8csEZQ1SgzFN75AS49PdRtZQJhSsCNdevUJJpspump/pools?page=1&sort=h24_volume_usd_desc | 200 | 2026-12-03T11:18:06Z | `a4fb693b1cf7cdd3` |
| s3 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:18:06Z | `f38730b122afa70d` |
| s4 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:18:06Z | `60e251caf327b4a5` |
| s5 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:18:06Z | `a5c13916e2e15927` |
| s6 | solana-rpc | https://mainnet.helius-rpc.com/?api-key=044675ca-4c5f-4358-823b-7e873a6529a2 | 200 | 2026-12-03T11:18:06Z | `f0d974dbc27aed9a` |
| s7 | rugcheck | https://api.rugcheck.xyz/v1/tokens/Dj8csEZQ1SgzFN75AS49PdRtZQJhSsCNdevUJJpspump/report | 200 | 2026-12-03T11:18:07Z | `936cb7c79abdf442` |

_Every figure above comes from the fetches in this table. Where a source published nothing, the report says "not published" instead of estimating. This is a data verdict, not investment advice._