# Superteam Vietnam — Winter Challenge / Race Updates
## Narration scripts (v1 & v2, each ≤ 2:00, English + burned-in subtitles)

VOICE: en-US-AndrewNeural, rate -5%
Format: one .mp3 per segment, paired with one still (docs/stvn/visuals/).

---

## VIDEO 1 — "The check I couldn't run"  (target 1:50)

### v1-01 · 00:00 — visual: seg01 (two-token comparison)
Two Solana tokens can look identical on a chart and be nothing alike.
One has real liquidity and revoked authorities.
The other can still be minted by its issuer.
I wanted a tool that tells me which is which — and I am not a Solana developer.

### v1-02 · visual: terminal.png (the audit command)
So I built MintScope on a 2009 laptop: two cores, three gigabytes of memory,
and an AI agent as my pair programmer.
Give it a mint address, and it reads CoinGecko market data, CoinGecko onchain
pool data, and Solana chain state, then writes a risk report.

### v1-03 · visual: card-biggest-number.png
The part I thought would be easy turned out to be the most useful number:
how much supply sits in the ten largest wallets.
That single check is where most of the damage hides.

### v1-04 · visual: card-wall.png (403 / 429 / method disabled)
It was my first wall. Public Solana endpoints refuse the call that returns the
largest accounts. I got a 403, then a 429, then endpoints that simply would not
serve the method.
The most important check in the product was the one I could not run myself.

### v1-05 · visual: card-provenance.png (grade A / grade B)
I could have quietly filled that gap with a third-party number and moved on.
Nobody would have noticed.
Instead I made provenance part of the product. Every value is grade A if I
fetched it, grade B if it came from somewhere else.
And a grade B check can never count as a pass — it is capped at warning.

### v1-06 · visual: 01-verdict.png
That one decision changed everything downstream.
The report says "not published" instead of guessing. The score drops when a
critical input is missing.
And every token audited so far is honestly labelled grade B on its own face.

### v1-07 · visual: card-close.png
So what I learned is this: the gap you refuse to hide is worth more than the
number you invent.
That is the whole reason MintScope exists.

---

## VIDEO 2 — "Make the tool say what it doesn't know"  (target 1:30)

### v2-01 · visual: card-title2.png
If you are building with a slow machine and a small budget, here is the piece
that mattered most to me: your limits are not the problem. Hiding them is.

### v2-02 · visual: 04-ledger.png (source ledger)
Every number in a MintScope report carries the URL that produced it, the status
code, the time it was fetched, and a hash of the response.
When a fetch fails, the row says "not published", and the score gets capped.

### v2-03 · visual: 03-checks.png (nine checks)
That made the product simpler, not weaker. Nine weighted rules, and a verdict
that can never read low risk while liquidity, depth, concentration or
authorities are warning.

### v2-04 · visual: seg06.png (watch mode terminal)
Then watch mode. It re-audits a watchlist unattended and only speaks when a
score falls by more than eight points.
Two cores, three gigabytes of memory, standard library Python, no GPU.
That is how this laptop still earns its keep.

### v2-05 · visual: card-close2.png (repo + site)
So the takeaway I would hand to any builder: make your tool say what it does
not know. It is the cheapest credibility you will ever buy.
And thanks to Superteam Vietnam for the pit crew this winter.
