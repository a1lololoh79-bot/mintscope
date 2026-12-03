# Positions

One page per seat. Each charter names what the seat owns, the number it is judged on,
the file it must produce, and what it is not allowed to do. Generated from
`workforce/roster.json` and the live system state, so the paper and the code cannot
drift apart quietly.

## The org

| Seat | Reports to | Owns | Judged on | Cadence |
|---|---|---|---|---|
| [CEO](ceo.md) | the owner | priorities, prices, kill decisions | revenue, decisions made | weekly |
| [COO](coo.md) | CEO | the dispatcher and the floor | queue health, share of green runs | every 15 min |
| [CTO](cto.md) | CEO | engine, RPC, reliability | audit success, seconds per audit | daily |
| [CFO](cfo.md) | CEO | books and unit economics | cost per audit, revenue booked | daily |
| [CCO](cco.md) | CEO | gates, disclosures, jurisdictions | findings caught before publishing | every page and post |
| [CRO](cro.md) | CEO | pipeline and outreach copy | real contacts, replies, invoices | every 4 h |
| [CMO](cmo.md) | CEO | channels and calendar | replies, qualified followers | daily |
| [scout](scout.md) | COO | finding work and material | queued items with real liquidity | every 2 h |
| [auditor](auditor.md) | COO | running the checks | audits produced, errors marked | hourly |
| [writer](writer.md) | COO | turning audits into articles | pages that pass the gate | every 6 h |
| [distributor](distributor.md) | COO | publishing, gated | posts live, nothing blocked | every 3 h |
| [marketwatch](marketwatch.md) | COO | watching the market worker | reported state, never bids | every 90 min |

## The rule that keeps this from being roleplay

Every seat needs three things or it does not exist:

1. **A metric** someone else can check.
2. **An artifact** on disk, so there is proof it ran.
3. **More than a day of backlog**, or it is a costume.

A seat that fails all three gets disabled rather than praised. Two seats are currently
partial and say so on their own pages: CMO is unfilled, and CRO has drafts but no real
contacts.

## Separation of duties

This is structural, not etiquette:

- The **writer** cannot approve its own page. The CCO gate runs on commit.
- The **auditor** cannot publish. The distributor can, but only through the statement gate.
- The **CRO** never sends. Its prompt says `SEND NOTHING`, and there is no send path wired.
- The **marketwatch** role reads the marketplace state and never bids. The worker loop is
  the single owner of `bids.json`, because two writers to one store both report success
  while corrupting it.

## Adding or removing a seat

1. Edit `workforce/roster.json`: id, job, `every_min`, model, toolsets, prompt.
2. The prompt must be self contained: workdir, budget in tool calls, exact inputs, exact
   output file, and the failure mode forbidden in words.
3. Run `python3 dispatch.py --role <id>` once and read the artifact, not the summary.
4. Add the page here, and only then let the timer pick it up.

Disable with `"enabled": false`. Nothing else needs to change.

## What the org has actually produced

- 42 token audits at provenance grade A, zero at grade B
- 50 watch snapshots across 5 tokens, alerts routed to Telegram
- 47 page reviews and 24 statement reviews, 6 statements blocked before sending
- 8 outreach records, of which 5 had bad contacts, which is the open problem
- revenue $0

The last line is the one that matters. Everything above is capacity. Nothing is income.
