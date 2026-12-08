# Post copy — Superteam Vietnam Race Updates

Each post needs: the video, a short caption, `@SuperteamVN` + `@solana`, and
`#WinterChallenge #RaceUpdates`. Keep the tags and hashtags in the caption body —
X does not count them as engagement.

---

## Video 1 — "The check I couldn't run" (v1.mp4, 1:44)

**X (≤ 280 chars):**

Two Solana tokens can look identical on a chart. One can still be minted by its issuer.

I built MintScope to tell them apart — on a 2009 laptop, 2 cores, 3 GB RAM.

The wall: public RPCs won't return largest holders. So provenance became the product.

#WinterChallenge #RaceUpdates @SuperteamVN @solana

**LinkedIn / Facebook:**

Two Solana tokens can look identical on a chart and be nothing alike. One has real
liquidity and revoked authorities; the other can still be minted by its issuer.

I am not a Solana developer. I built MintScope on a 2009 laptop — two cores, three
gigabytes of memory, and an AI agent as my pair programmer — so that a mint address
comes back as a risk report where every number carries the fetch that produced it.

The part I expected to be easy was the wall: holder concentration. Public Solana
endpoints refuse `getTokenLargestAccounts` — 403, then 429, then endpoints that will
not serve the method at all. The most useful check in the product was the one I
could not run myself.

Instead of quietly filling the gap with a third-party number, I made provenance part
of the product: grade A if MintScope fetched it, grade B if it came from somewhere
else, and a grade B check can never count as a pass — it is capped at warning.

Lesson: the gap you refuse to hide is worth more than the number you invent.

Built for the Superteam Vietnam Winter Challenge. @SuperteamVN @solana
#WinterChallenge #RaceUpdates

---

## Video 2 — "Make the tool say what it doesn't know" (v2.mp4, 1:19)

**X (≤ 280 chars):**

Building on a slow machine? Your limits are not the problem. Hiding them is.

Every number in a MintScope report carries its URL, status code, fetch time and body hash. A failed fetch says "not published" — and caps the score.

Then watch mode started finding things.

#WinterChallenge #RaceUpdates @SuperteamVN @solana

**LinkedIn / Facebook:**

If you are building with a slow machine and a small budget, the piece that mattered
most to me was not a feature. It was a rule: your limits are not the problem, hiding
them is.

Every number in a MintScope report carries the URL that produced it, the status code,
the time it was fetched, and a hash of the response body. When a fetch fails, the row
says "not published" and the score is capped. That made the product simpler, not
weaker: nine weighted rules, and a verdict that can never read low risk while
liquidity, depth, concentration or authorities are warning.

Then watch mode — re-auditing a watchlist unattended, speaking only when a score falls
more than eight points — started finding things: a token at 55/100 high risk on
liquidity and price impact, another at 35/100 extreme risk.

Two cores, three gigabytes of memory, standard-library Python, no GPU. That is how
this laptop still earns its keep.

Built for the Superteam Vietnam Winter Challenge. @SuperteamVN @solana
#WinterChallenge #RaceUpdates
