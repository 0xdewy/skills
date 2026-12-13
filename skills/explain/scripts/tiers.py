#!/usr/bin/env python3
"""Check a three-tier explanation: character caps, no shared sentences. Reads stdin."""
import re
import sys

CAPS = {"250": 250, "500": 500, "1000": 1000}
text = sys.stdin.read()
parts = re.split(r"^## (250|500|1000)\s*$", text, flags=re.M)
found = {k: v.strip() for k, v in zip(parts[1::2], parts[2::2])}
ok = True
seen = {}
for tier, cap in CAPS.items():
    if tier not in found:
        print(f"MISSING ## {tier}")
        ok = False
        continue
    n = len(found[tier])
    print(f"{tier}: {n} chars {'ok' if n <= cap else 'OVER'}")
    ok &= n <= cap
    for sent in re.split(r"(?<=[.!?])\s+", found[tier]):
        key = re.sub(r"\W+", " ", sent.lower()).strip()
        if len(key) < 20:
            continue
        if key in seen and seen[key] != tier:
            print(f"SHARED {seen[key]}/{tier}: {sent[:60]}")
            ok = False
        seen.setdefault(key, tier)
sys.exit(0 if ok else 1)
