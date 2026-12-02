# Demo narration (3 minutes max)

Target: ~400 words at ~140 wpm. Each numbered block is one audio file
(`docs/narration/01.mp3` ...) paired with one still (`docs/visuals/seg01.png`).

## 01 - hook  (visual: two-panel comparison card)

Two Solana tokens can look identical on a chart and be nothing alike.
One has half a million dollars of pooled liquidity, both authorities revoked,
and a healthy holder spread. The other has four thousand dollars of liquidity,
an issuer who can still mint, and eighty five percent of supply in ten wallets.
MintScope measures the difference.

## 02 - what it does  (visual: terminal.png)

Give it a mint address. It reads CoinGecko market data, CoinGecko onchain pool
data, and Solana chain state, scores nine rules, and writes a report.
Every figure is printed with the fetch that produced it: the URL, the status
code, the time it was read, and a hash of the response body. If a source
published nothing, the report says not published. It never fills the gap with a
guess.

## 03 - Coingecko  (visual: 02-numbers.png)

CoinGecko does the part a price chart hides. The market endpoint gives price,
market cap, fully diluted valuation and twenty four hour volume. The onchain
endpoints go further: total pool reserves, the deepest pool actually trading the
token, how old that pool is, and its twenty four hour buys and sells. From those
fields, MintScope computes liquidity depth, turnover against liquidity, and the
slippage a one thousand dollar sell would take. Remove the key and those checks
do not disappear quietly; they turn unknown, and the score is capped.

## 04 - Solana  (visual: 03-checks.png)

Solana RPC answers what only the chain knows. Is the mint authority still live?
The freeze authority? How much supply sits in the ten largest accounts, and does
the token program carry Token twenty twenty two extensions, like a transfer fee
or a transfer hook? Free public endpoints refuse the holder call, so MintScope
falls back to a public report, labels that row as a third party reading, caches
it for six hours, and says so in the report. If both fail, the check stays
unknown, and that costs the score.

## 05 - verdict  (visual: 01-verdict.png)

Nine weighted checks roll into one score. Unknown critical inputs cap it at fifty five, and if liquidity, depth, concentration or authorities warn, the verdict cannot read low risk, whatever the average says. Unknown critical inputs cap it at
fifty five, so a blind spot can never look like a clean bill of health. Bonk
scores REPLACE_SCORE. and the report shows which inputs produced each check.

## 06 - watch mode  (visual: seg06 terminal watch)

Running unattended, mintscope watch re-audits a watchlist on an interval, writes
one line per token, and only alerts when a score falls by more than eight points.
Quiet log, nothing changed. It is standard library Python, no GPU, a few seconds
per token.

## 07 - close  (visual: 04-ledger.png)

Every number traceable, every gap labelled. MintScope is autonomous due
diligence for the long tail of Solana tokens.
