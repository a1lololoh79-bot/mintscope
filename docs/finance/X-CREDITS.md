# X API credits: the $10

Verified from the developer console on 2026-12-03, not estimated.

## Balance

| | |
|---|---|
| **Total balance** | **$7.60** |
| Paid credits | $5.00 (untouched) |
| Free credits | $2.60 |
| **Consumed so far** | **$2.40**, all of it from the $5 gift |

The gift is being spent first, which is the intended order. When the free balance
reaches zero the $5 paid balance starts draining, and the gift expires 2027-03-02
whether it is used or not.

## What the $2.40 bought

The console reports the last 30 days, and all activity is on 2 and 3 December:

| Day | Reads | User interactions | Post with URL | Post | Total requests |
|---|---|---|---|---|---|
| Dec 2 | 1 | 0 | 3 | 2 | 7 |
| Dec 3 | 27 | 27 | 5 | 5 | 45 |
| **Total** | **28** | **27** | **8** | **7** | **52** |

81 billable events, 52 requests, **$2.40**. That is roughly **3 cents per billable
event**.

## The estimate I published earlier was wrong

I told you posting cost about three cents for two posts, so $10 would cover hundreds of
posts. The console says otherwise: $2.40 went in two days, and posts were the minority
of it. The expensive line is **user interactions**, 27 of them on 3 December, of which
12 were the follows recorded in `docs/growth/state.json` at 09:53Z. Reads cost too, 28
of those.

So the budget is not a posting budget. It is a **calling budget**: every follow, like
and lookup is a billed event, and posting is cheap by comparison.

## What $7.60 means

| If we keep doing | Daily burn | Runway |
|---|---|---|
| Yesterday's mix (follows, likes, reads, posts) | ~$2.40 | about 3 days |
| Posting only, 9 posts a day | ~$0.30 | about 25 days |
| Posting only, 2 posts a day | ~$0.07 | beyond the gift's expiry |

The gift expires 2027-03-02, so the second constraint is time, not money, and neither
is the real one. Nine posts in 25 hours produced no measured conversation. The binding
constraint is that nobody is answering.

## Published posts

Nine, all live, listed in `docs/growth/published.jsonl` with ids decoded from the
snowflake timestamps and text read back through free oEmbed:

| When (UTC) | Post | Subject |
|---|---|---|
| 12-02 18:00 | [2128187506676130224](https://x.com/A1lololoh79/status/2128187506676130224) | launch |
| 12-02 18:00 | [2128187526389358597](https://x.com/A1lololoh79/status/2128187526389358597) | hackathon entry |
| 12-02 19:25 | [2128208996662395329](https://x.com/A1lololoh79/status/2128208996662395329) | BONK top-10 at 36.3% |
| 12-02 22:35 | [2128256836893814869](https://x.com/A1lololoh79/status/2128256836893814869) | $215k pool against $190M cap |
| 12-03 01:47 | [2128305166743122303](https://x.com/A1lololoh79/status/2128305166743122303) | fresh pool, $1,585 liquidity |
| 12-03 08:01 | [2128399208311103498](https://x.com/A1lololoh79/status/2128399208311103498) | SCRVAN, top holder is the pool |
| 12-03 11:38 | [2128453871777509733](https://x.com/A1lololoh79/status/2128453871777509733) | btc safe, sells vs buys |
| 12-03 15:00 | [2128504703080431624](https://x.com/A1lololoh79/status/2128504703080431624) | 53.77x turnover on a $10 pool |
| 12-03 18:52 | [2128563127960867159](https://x.com/A1lololoh79/status/2128563127960867159) | BITMAN, $0.2784 pool |

## Rules that follow from the real numbers

1. **No interaction runs without a cap.** Follow and like loops bill per event. A cap of
   10 per day keeps that line under $0.30.
2. **Posting stays at 1 to 2 a day**, which is the distributor's existing rule, and it
   is now a cost rule as well as a quality one.
3. **Reads are not free.** Verifying a post through oEmbed costs nothing, but `/2/`
   lookups bill. Prefer local evidence.
4. **Check the balance weekly**, from the console, because the API cannot report it
   (`/2/usage/tweets` returns 403 for user-context tokens).
