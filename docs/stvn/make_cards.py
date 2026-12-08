#!/usr/bin/env python3
"""Render the still cards for the STVN Race Updates videos (1920x1080)."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG_TOP, BG_BOT = (13, 16, 19), (21, 27, 34)
GOLD = (240, 180, 41)
WHITE = (242, 245, 248)
MUTED = (139, 149, 163)
RED = (232, 93, 84)
GREEN = (94, 200, 132)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "visuals")


def canvas():
    img = Image.new("RGB", (W, H), BG_TOP)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT)))
    return img, d


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=font) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def block(d, text, font, xy, maxw, fill, leading=1.25, align="left"):
    x, y = xy
    lh = int(font.size * leading)
    for line in wrap(d, text, font, maxw):
        w = d.textlength(line, font=font)
        if align == "center":
            d.text((x + (maxw - w) / 2, y), line, font=font, fill=fill)
        else:
            d.text((x, y), line, font=font, fill=fill)
        y += lh
    return y


def label(d, text, xy, color=GOLD):
    f = ImageFont.truetype(MONOB, 26)
    d.text(xy, text.upper(), font=f, fill=color)


def save(img, name):
    p = os.path.join(OUT, name)
    img.save(p, "PNG")
    print("wrote", p)


def card_concentration():
    img, d = canvas()
    label(d, "top-10 holders", (140, 150))
    f = ImageFont.truetype(BOLD, 300)
    d.text((130, 210), "50.06", font=f, fill=WHITE)
    sf = ImageFont.truetype(BOLD, 120)
    d.text((130 + d.textlength("50.06", font=f), 340), "%", font=sf, fill=GOLD)
    f2 = ImageFont.truetype(REG, 46)
    d.text((140, 600), "of supply in ten wallets — LONE, a token with 4 holders in total", font=f2, fill=(206, 214, 224))
    f3 = ImageFont.truetype(MONO, 32)
    d.text((140, 700), "read from a third-party fallback: the chain would not answer", font=f3, fill=MUTED)
    d.line([(140, 790), (1780, 790)], fill=(52, 62, 72), width=2)
    f4 = ImageFont.truetype(REG, 38)
    d.text((140, 830), "Every token audited so far lands on that fallback. It is labelled, not hidden.", font=f4, fill=MUTED)
    save(img, "card-concentration.png")


def card_wall():
    img, d = canvas()
    label(d, "the first wall", (140, 130), RED)
    f = ImageFont.truetype(BOLD, 96)
    d.text((140, 190), "The most useful check", font=f, fill=WHITE)
    d.text((140, 300), "was the one I could not run.", font=f, fill=WHITE)
    mono = ImageFont.truetype(MONO, 44)
    y = 470
    rows = [("getTokenLargestAccounts", "requested", MUTED),
            ("403 Forbidden", "public RPC", RED),
            ("429 Too Many Requests", "public RPC", RED),
            ("method not served", "public RPC", RED)]
    for left, right, col in rows:
        d.text((140, y), left, font=mono, fill=col)
        rw = d.textlength(right, font=ImageFont.truetype(MONO, 34))
        d.text((1780 - rw, y + 6), right, font=ImageFont.truetype(MONO, 34), fill=(110, 120, 132))
        y += 84
    d.line([(140, 820), (1780, 820)], fill=(52, 62, 72), width=2)
    block(d, "Holder concentration is where the damage hides — and it was the one number "
             "I could not fetch myself.", ImageFont.truetype(REG, 36), (140, 860), 1600,
          (206, 214, 224), 1.3)
    save(img, "card-wall.png")


def card_provenance():
    img, d = canvas()
    label(d, "so I made provenance part of the product", (140, 130))
    f = ImageFont.truetype(BOLD, 88)
    d.text((140, 190), "Every number is graded", font=f, fill=WHITE)
    # panel A
    d.rounded_rectangle([(140, 360), (930, 830)], radius=24, outline=GREEN, width=3, fill=(17, 24, 24))
    d.text((190, 400), "GRADE A", font=ImageFont.truetype(MONOB, 54), fill=GREEN)
    block(d, "MintScope fetched it itself: URL, status code, fetch time and a hash of the body are in the ledger.",
          ImageFont.truetype(REG, 40), (190, 490), 690, (216, 224, 232), 1.3)
    d.text((190, 740), "can pass", font=ImageFont.truetype(MONO, 34), fill=GREEN)
    # panel B
    d.rounded_rectangle([(990, 360), (1780, 830)], radius=24, outline=GOLD, width=3, fill=(24, 22, 16))
    d.text((1040, 400), "GRADE B", font=ImageFont.truetype(MONOB, 54), fill=GOLD)
    block(d, "At least one check relies on a third-party reading. It is reported, labelled, and it is capped.",
          ImageFont.truetype(REG, 40), (1040, 490), 690, (216, 224, 232), 1.3)
    d.text((1040, 740), "capped at warn — never a pass", font=ImageFont.truetype(MONO, 30), fill=GOLD)
    f4 = ImageFont.truetype(REG, 38)
    d.text((140, 890), "A blind spot can never look like a clean bill of health.", font=f4, fill=MUTED)
    save(img, "card-provenance.png")


def card_alerts():
    img, d = canvas()
    label(d, "watch mode, unattended", (140, 120))
    f = ImageFont.truetype(BOLD, 76)
    d.text((140, 175), "It started finding things", font=f, fill=WHITE)
    mono = ImageFont.truetype(MONOB, 46)
    reg = ImageFont.truetype(MONO, 32)
    y = 330
    d.text((140, y), "TOKEN", font=reg, fill=MUTED)
    d.text((900, y), "SCORE", font=reg, fill=MUTED)
    d.text((1200, y), "VERDICT", font=reg, fill=MUTED)
    d.text((1440, y), "WHY", font=reg, fill=MUTED)
    y += 70
    rows = [("MGOAT", "35.0", "extreme risk", "liquidity, turnover", RED),
            ("CLAUDIA", "48.1", "high risk", "liq, price impact", GOLD),
            ("DezXAZ8z", "55.0", "high risk", "—", GOLD)]
    for name, score, verdict, why, col in rows:
        d.text((140, y), name, font=mono, fill=WHITE)
        d.text((900, y), score, font=mono, fill=col)
        d.text((1200, y), verdict, font=reg, fill=col)
        d.text((1440, y), why, font=reg, fill=MUTED)
        d.line([(140, y + 62), (1780, y + 62)], fill=(44, 53, 62), width=1)
        y += 84
    f4 = ImageFont.truetype(REG, 38)
    d.text((140, 890), "Quiet log when nothing changes. Speaks only when a score falls more than 8 points.", font=f4, fill=MUTED)
    save(img, "card-alerts.png")


def card_terminal():
    """Terminal-style still rendered from the recorded keyed run in docs/visuals/terminal-audit.txt."""
    img, d = canvas()
    mono = ImageFont.truetype(MONO, 34)
    lines = [
        ("$ python3 -m mintscope audit DezXAZ8z...pump263 --md reports/bonk.md", MUTED),
        ("", MUTED),
        ("BONK: moderate risk (80.2/100) - 8 pass / 0 warn / 1 fail / 0 unverified", GREEN),
        ("", MUTED),
        ("$ python3 -m mintscope audit BBmi1yUq...63pump --md reports/thin.md", MUTED),
        ("", MUTED),
        ("Lone: high risk (45.0/100) - 4 pass / 0 warn / 3 fail / 2 unverified", GOLD),
        ("", MUTED),
        ("$ ls reports/  ->  bonk.md bonk.html bonk.json thin.md thin.html watch.jsonl", MUTED),
    ]
    y = 200
    for text, col in lines:
        if text:
            d.text((110, y), text, font=mono, fill=col)
        y += 62
    d.line([(110, 860), (1810, 860)], fill=(48, 56, 64), width=2)
    d.text((110, 890), "recorded 2026-12-02T15:41Z \u00b7 every figure traceable to its fetch",
           font=ImageFont.truetype(MONO, 28), fill=(110, 120, 132))
    save(img, "terminal-keyed.png")


def card_title2():
    img, d = canvas()
    label(d, "superteam vietnam · winter challenge", (140, 300))
    f = ImageFont.truetype(BOLD, 108)
    block(d, "Make the tool say what it does not know", f, (140, 370), 1620, WHITE, 1.15)
    d.line([(140, 700), (620, 700)], fill=GOLD, width=6)
    f2 = ImageFont.truetype(REG, 44)
    d.text((140, 750), "What I changed while building MintScope", font=f2, fill=(206, 214, 224))
    save(img, "card-title2.png")


def card_close():
    img, d = canvas()
    f = ImageFont.truetype(BOLD, 84)
    block(d, "The gap you refuse to hide is worth more than the number you invent.", f, (140, 330), 1640, WHITE, 1.25)
    d.line([(140, 700), (620, 700)], fill=GOLD, width=6)
    d.text((140, 750), "MintScope — autonomous due diligence for Solana tokens", font=ImageFont.truetype(REG, 42), fill=(206, 214, 224))
    save(img, "card-close.png")


def card_close2():
    img, d = canvas()
    f = ImageFont.truetype(BOLD, 76)
    d.text((140, 260), "Standard-library Python.", font=f, fill=WHITE)
    d.text((140, 360), "Two cores. Three gigabytes. No GPU.", font=f, fill=WHITE)
    d.line([(140, 520), (620, 520)], fill=GOLD, width=6)
    monob = ImageFont.truetype(MONOB, 40)
    d.text((140, 580), "github.com/a1lololoh79-bot/mintscope", font=monob, fill=GOLD)
    d.text((140, 650), "a1lololoh79-bot.github.io/mintscope", font=monob, fill=GOLD)
    f4 = ImageFont.truetype(REG, 40)
    d.text((140, 780), "Every number traceable. Every gap labelled.", font=f4, fill=MUTED)
    save(img, "card-close2.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn in (card_concentration, card_wall, card_provenance, card_alerts, card_terminal,
               card_title2, card_close, card_close2):
        fn()
