# MintScope

**An autonomous due-diligence agent for Solana tokens.** Give it a mint address; it
reads CoinGecko market and onchain data plus Solana RPC state, then writes a risk
report where **every number is traceable to the exact fetch that produced it**.

Built for the [Long Tail hackathon](https://superteam.fun/earn/hackathon/long-tail)
(AI Agents track), Coingecko API x Superteam, December 2026.

## Why it exists

The long tail of Solana tokens is where most of the damage happens: a token with
$4k of liquidity, a live mint authority and 85% of supply in ten wallets looks
exactly like a token with $4M of liquidity and revoked authorities on a chart
thumbnail. The difference is measurable, but the measurements live in three
places that don't talk to each other:

| Question | Where the answer lives |
|---|---|
| Price, market cap, FDV, 24h volume | CoinGecko market data |
| Pooled liquidity, pool age, buyers/sellers, DEX spread | CoinGecko onchain (`/onchain/networks/solana/...`) |
| Mint authority, freeze authority, top-10 holders, Token-2022 extensions | Solana JSON-RPC |

MintScope joins them, scores a fixed set of rules, and prints its work.

## Provenance: grade A and grade B

Every report carries a provenance grade, because a score is only worth what its
inputs are worth.

| Grade | Meaning |
|---|---|
| **A** | Every check was derived from a fetch MintScope performed itself - the URL, HTTP status, fetch time and body hash are in the ledger. |
| **B** | At least one check depends on a third-party reading. Reported, labelled, and **capped at `warn`** - it can never count as a pass. |

The difference is almost always one method: `getTokenLargestAccounts`. Public
Solana endpoints refuse it (403, 429, or method-disabled), so concentration falls
back to a third-party report. At the time of writing **every audited token is
grade B, and the index says so on its face.**

Grade A requires a keyed RPC. Install one in a single command - it is probed before
it is saved, so a key that cannot answer the holder query is rejected rather than
silently producing grade B forever:

```bash
python3 scripts/set_rpc.py --url "https://mainnet.helius-rpc.com/?api-key=XXXX"
python3 scripts/set_rpc.py --status     # probe whatever is configured
```

A free Helius or QuickNode tier is sufficient. This is the honest gap in the
"every figure traceable to our own chain read" claim, and the only thing that closes
it is that key - not more code.

## Design rules it holds itself to

1. **No invented numbers.** If a source published nothing, the report says
   `not published` and the check is `UNKNOWN`, never an estimate dressed as data.
2. **Every figure has a source id.** The report ends with a ledger of every
   fetch: URL, HTTP status, timestamp, and a hash of the body. A reviewer can
   re-fetch and compare.
3. **Unknowns are not free passes.** An unverified *critical* input (liquidity,
   concentration, authorities) caps the headline score at 55 instead of being
   dropped from the average.
4. **Read-only.** It never signs, never spends, never needs a private key.

## Quick start

```bash
git clone https://github.com/a1lololoh79-bot/mintscope && cd mintscope
cp .env.example .env            # optional: add your CoinGecko key
python3 -m mintscope audit DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 \
  --md report.md --html report.html --json evidence.json
```

Python 3.10+. No third-party packages: standard library only.

## What a run does

1. `GET /coins/solana/contract/{mint}` — CoinGecko market data.
2. `GET /onchain/networks/solana/tokens/{mint}` — CoinGecko onchain overview
   (liquidity, 24h volume, FDV).
3. `GET /onchain/networks/solana/tokens/{mint}/pools?sort=h24_volume_usd_desc` —
   the pools actually trading the token; the deepest one becomes the primary pool
   for liquidity, volume and age.
4. `getAccountInfo`, `getTokenSupply`, `getTokenLargestAccounts` — Solana RPC,
   for authorities, supply, concentration and Token-2022 extensions.
5. Nine rules score the facts; the weighted score, the verdict, and any cap are
   printed with the inputs each rule used.

## The nine checks

| Check | Weight | Fails when |
|---|---|---|
| Trading liquidity | 0.20 | pooled reserves < $25k floor (configurable) |
| Liquidity against market cap | 0.14 | pooled depth < 0.2% of market cap |
| Volume against liquidity | 0.10 | turnover < 0.01x (dormant) or > 20x (churn/wash) |
| Holder concentration | 0.16 | top-10 > 80%; warns above 60% |
| Mint and freeze authority | 0.13 | either authority still live |
| Pool age | 0.08 | main pool younger than 72h |
| Probe price impact | 0.08 | a $1,000 trade moves price > 15% (estimate) |
| Token-2022 extensions | 0.05 | transfer fee / transfer hook / permanent delegate present |
| Circulating vs FDV | 0.06 | under 25% of FDV is circulating |

Thresholds live in `mintscope/rules.py` and can be overridden with environment
variables (`MINSCOPE_MIN_LIQUIDITY_USD`, `MINSCOPE_MAX_TOP10_PCT`,
`MINSCOPE_MIN_POOL_AGE_HOURS`, `MINSCOPE_MAX_IMPACT_1K_PCT`).

## The autonomous mode

```bash
cp watchlist.example.txt watchlist.txt
python3 -m mintscope watch --file watchlist.txt --interval 900 --drop 8 \
  --state reports/watch_state.json --journal reports/watch.jsonl
```

Each cycle re-audits every mint, appends a JSONL line, and raises an alert only
when the score falls by more than `--drop` points, so a quiet log means nothing
changed. `--webhook` posts the alert JSON to any endpoint (Telegram, Slack, your
own bot); with no webhook it prints to stdout and writes the journal.

## Configuration

| Variable | Meaning |
|---|---|
| `COINGECKO_API_KEY` | Demo / Analyst / Pro key. **Required for onchain liquidity and pool data.** |
| `COINGECKO_BASE_URL` | Override the API host (Pro plan vs public). |
| `SOLANA_RPC_URLS` | Comma-separated RPC endpoints, tried in order (default: publicnode, mainnet-beta). |
| `MINSCOPE_*` | Rule thresholds, see above. |
| `MINSCOPE_WEBHOOK` | Default webhook for watch alerts. |

Without a CoinGecko key the agent still runs: it degrades to market data plus
chain facts, marks every liquidity/pool check `UNKNOWN`, and says so in the
report's "What this audit could not read" section. That degradation is
deliberate and visible, not silent.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## How CoinGecko data is used

- `/coins/solana/contract/{mint}` for price, market cap, FDV, 24h volume and
  circulating supply (this is the "is it real" layer).
- `/onchain/networks/solana/tokens/{mint}` and its `/pools` endpoint for pooled
  reserves, pool age, per-pool 24h volume and buyer/seller counts (this is the
  "can you actually trade it" layer). The deepest pool is selected explicitly,
  and the report names it.

## How Solana is used

- `getAccountInfo` (jsonParsed) on the mint: decimals, supply, mint authority,
  freeze authority, and Token-2022 extensions.
- `getTokenLargestAccounts` + `getTokenSupply`: top-10 concentration as a share
  of supply, which is the check CoinGecko cannot answer.
- A keyed endpoint first when one is configured (`scripts/set_rpc.py`), then the
  free endpoints, with retry/backoff because the public ones rate-limit; every RPC
  call is in the ledger with its endpoint and response hash.

## Data flow

```
 mint address
      |
      +--> CoinGecko  /coins/solana/contract/{mint} ......... price, mcap, FDV, 24h vol
      +--> CoinGecko  /onchain/networks/solana/tokens/{mint} . reserves, FDV, top pools
      |                /tokens/{mint}/pools .................. deepest pool, age, buyers/sellers
      +--> Solana RPC getAccountInfo ....................... authorities, decimals, T-2022 extensions
      |                getTokenSupply ...................... supply
      |                getTokenLargestAccounts ............. top-10 concentration
      |
      +--> RugCheck (fallback only, labelled) ............... concentration when free RPC refuses
      |
      v
  9 deterministic rules  ->  weighted score + cap on unverified criticals
      |
      +--> evidence.json   (every fetch: url, status, time, sha256)
      +--> report.md       (human readable, per-check inputs and source ids)
      +--> report.html     (standalone, no assets, printable)
```

The fallback matters: the free RPC endpoints 403 or 429 on
`getTokenLargestAccounts`, so the chain read often fails. MintScope then reads
the public RugCheck report, caches the shaped numbers for 6 hours, records the
RugCheck URL in the ledger, and prints `rugcheck-fallback` as the source of that
row. If RugCheck also fails, the check stays `UNKNOWN` and the score is capped.
Nothing is filled in by guesswork at any step.

## Limits, stated plainly

- **Not for stablecoins or wrapped assets.** A fiat-backed stablecoin scores badly
  here because it has a live mint authority by design and its market cap dwarfs its
  pool depth. The rules measure tradeability of a long-tail token, not the solvency
  of a stablecoin; the verdict says "risk" where this audit cannot tell the two apart.
- The price-impact figure is a constant-product *estimate*, labelled as such.
- Top-10 concentration counts pool vaults as holders when the issuer holds them;
  it is a conservative signal, not a perfect one.
- Liquidity across pools is not summed; the deepest pool is used and named.
- Not investment advice.

## License

MIT.
