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
