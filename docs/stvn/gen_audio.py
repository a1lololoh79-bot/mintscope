#!/usr/bin/env python3
"""Generate narration audio for the STVN Race Updates videos (docs/stvn/narration)."""
import asyncio, os, subprocess, json

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "narration")
VOICE = "en-US-AndrewNeural"
RATE = "-5%"

SEGMENTS = {
 "v1-01": "Two Solana tokens can look identical on a chart and be nothing alike. "
          "One has real liquidity and revoked authorities. The other can still be minted by its issuer. "
          "I wanted a tool that tells me which is which, and I am not a Solana developer.",
 "v1-02": "So I built MintScope on a 2009 laptop: two cores, three gigabytes of memory, "
          "and an AI agent as my pair programmer. Give it a mint address, and it reads CoinGecko market data, "
          "CoinGecko onchain pool data, and Solana chain state, then writes a risk report.",
 "v1-03": "The part I thought would be easy turned out to be the most useful number: "
          "how much supply sits in the ten largest wallets. That single check is where most of the damage hides.",
 "v1-04": "It was my first wall. Public Solana endpoints refuse the call that returns the largest accounts. "
          "I got a 403, then a 429, then endpoints that simply would not serve the method. "
          "The most important check in the product was the one I could not run myself.",
 "v1-05": "I could have quietly filled that gap with a third party number and moved on. Nobody would have noticed. "
          "Instead I made provenance part of the product. Every value is grade A if I fetched it, "
          "grade B if it came from somewhere else. And a grade B check can never count as a pass. "
          "It is capped at warning.",
 "v1-06": "That one decision changed everything downstream. The report says not published instead of guessing. "
          "The score drops when a critical input is missing. "
          "And every token audited so far is honestly labelled grade B on its own face.",
 "v1-07": "So what I learned is this: the gap you refuse to hide is worth more than the number you invent. "
          "That is the whole reason MintScope exists.",
 "v2-01": "If you are building with a slow machine and a small budget, here is the piece that mattered most to me. "
          "Your limits are not the problem. Hiding them is.",
 "v2-02": "Every number in a MintScope report carries the URL that produced it, the status code, "
          "the time it was fetched, and a hash of the response. When a fetch fails, the row says not published, "
          "and the score gets capped.",
 "v2-03": "That made the product simpler, not weaker. Nine weighted rules, and a verdict that can never read "
          "low risk while liquidity, depth, concentration or authorities are warning.",
 "v2-04": "Then watch mode. It re-audits a watchlist unattended and only speaks when a score falls by more than "
          "eight points. Two cores, three gigabytes of memory, standard library Python, no GPU. "
          "That is how this laptop still earns its keep.",
 "v2-05": "And it started finding things. One token scored fifty five out of a hundred, high risk, "
          "and the report named why: liquidity and price impact. Another fell to thirty five, extreme risk. "
          "Those alerts now run on a schedule on this machine, unattended.",
 "v2-06": "So the takeaway I would hand to any builder: make your tool say what it does not know. "
          "It is the cheapest credibility you will ever buy. And thanks to Superteam Vietnam for the pit crew this winter.",
}


async def gen(key, text):
    import edge_tts
    path = os.path.join(OUT, key + ".mp3")
    await edge_tts.Communicate(text, VOICE, rate=RATE).save(path)
    return path


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "default=nw=1:nk=1", p], capture_output=True, text=True).stdout.strip())


async def main():
    os.makedirs(OUT, exist_ok=True)
    for key, text in SEGMENTS.items():
        p = await gen(key, text)
        print(f"{key}\t{dur(p):6.2f}s\t{len(text.split()):3d} words")
    v1 = sum(dur(os.path.join(OUT, k + ".mp3")) for k in SEGMENTS if k.startswith("v1"))
    v2 = sum(dur(os.path.join(OUT, k + ".mp3")) for k in SEGMENTS if k.startswith("v2"))
    print(f"\nVIDEO1 total {v1:.1f}s   VIDEO2 total {v2:.1f}s")

asyncio.run(main())
