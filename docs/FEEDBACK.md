# Feedback log

Outside comments, what they claimed, what we did, and what would change the decision.
A comment is evidence, not instruction: it gets a verdict, and the verdict can be "no".

## 2026-12-02 — "CLI-only, so it stays a niche developer tool"

**Source:** third-party opinion relayed by the owner.
**Claim:** everyday traders already have free visual tools (RugCheck, DexScreener,
Birdeye); MintScope runs in a terminal, so it stays niche without a web interface or
Telegram bot.

**Verdict: accepted in part, rejected in part.**

- Accepted: a CLI is not a retail distribution channel. Nobody installs Python to
  check a token. Nothing in our own behaviour contradicted this.
- Rejected: that we are competing for the same job. Those tools return a score and
  no provenance. Our pages publish the endpoint, HTTP status, fetch time and body
  hash behind every figure. That matters to a treasury, a marketplace resolving a
  dispute, or another agent — not to someone glancing at a chart.

**Shipped in response:** static per-token pages and a searchable index
(`tokens.html`, `t/<mint>.html`) plus `tokens.json`, generated automatically after
each audit run. No server, no monthly cost. The CLI remains the engine.

**Still open, with the reason:**
- Telegram bot — correct diagnosis of the retail gap; blocked on a BotFather token
  (owner action), implementable as long-polling on this box.
- MCP/HTTP wrapper — lets agents call an audit and pay per call; `tokens.json` is
  the first half.

**What would change our mind:** if the pages get traffic and nobody converts,
distribution is the constraint and the bot becomes urgent. If they get no traffic at
all, the problem is discovery, and a bot changes nothing.

## How to take a comment

1. Write the claim in their words, not a paraphrase that is easier to answer.
2. Find the assumption the claim rests on. This one rested on "our buyer is a retail
   trader", which we have never verified and which our revenue path contradicts.
3. Separate the part that is true from the part that is a preference.
4. Do the cheap experiment before arguing. Here that was four pages and an index,
   which took one script.
5. Record the verdict even when it is "no", so the next person does not relitigate it.

## Standing questions worth asking reviewers

- Would you pay for this, and for which decision?
- What would you need to see before citing it to someone else?
- Which of these numbers would you actually act on — and which are decoration?

## 2026-12-02 (second opinion) — three execution risks

**Source:** another model's assessment of the repo, relayed by the owner.
**Verdict: all three accepted. The third one is not a risk, it is a present fact.**

1. *Distribution and trust take time* — accepted, and structural. What we can build
   without funding is the thing trust is made of: a public, dated, hash-stamped
   archive that grows automatically. The auditor now publishes a page per audit, so
   the track record accumulates whether or not anyone is watching.
2. *Low switching costs for builders* — accepted, and not the moat. The code is
   deliberately simple; it is meant to be readable. The moat is the accumulated
   archive, the compliance record, and distribution, none of which a copy of the
   engine gives you.
3. *Data dependency on a competitor* — accepted, and worse than described. See below.

### What the third risk actually measured

Before writing anything down, the claim was tested. Result: **4 of 4 audited tokens
were grade B**, meaning every one of them read holder concentration from RugCheck
because the free Solana RPCs refuse `getTokenLargestAccounts`. So the pitch "audit
the auditor" was, for that check, citing a competitor.

Fixed the part that was ours to fix:

- A third-party reading can no longer produce a clean **pass**; it is capped at
  **warn** with a note naming the source.
- Every report now carries a **provenance grade**: A = every check from a fetch we
  made ourselves, B = at least one third-party reading. It is printed on the page,
  in `tokens.json`, and on the index.
- The index states plainly that every current token is grade B and why.

Not fixed, and it needs the owner: a paid or keyed RPC (Helius/QuickNode free tier)
is the only way to make concentration a grade-A chain read. Until then the honest
label is B, and the commercial pitch must be "labelled provenance" rather than
"independent verification".

### The one number to watch

Share of tokens at grade A. It is 0% today. It is the difference between a product
whose claim is true and one whose claim is aspirational.
