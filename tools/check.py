#!/usr/bin/env python3
"""Validate words.txt and confirm every audio clip exists. Exit code 1 on problems."""
import re
import sys

from wordlist import AUDIO, KINDS, parse, slug


def main():
    problems = []
    seen = {}
    slugs = {}
    count = 0
    for n, parts, e in parse():
        count += 1
        w = e["word"]
        where = f"line {n} ({w or '?'})"
        if len(parts) not in (7, 8):
            problems.append(f"{where}: has {len(parts)} fields, expected 7 or 8")
            continue
        if e["tier"] not in {"1", "2", "3", "4", "5"}:
            problems.append(f"{where}: tier must be 1-5, got {e['tier']!r}")
        for f in ("word", "pos", "lang", "definition", "sentence"):
            if not e[f]:
                problems.append(f"{where}: empty {f}")
        key = w.lower()
        if key in seen:
            problems.append(f"{where}: duplicate of line {seen[key]}")
        seen[key] = n
        s = slug(w)
        if s in slugs and slugs[s] != key:
            problems.append(f"{where}: slug {s!r} collides with {slugs[s]!r}")
        slugs[s] = key
        if key and key in e["definition"].lower():
            problems.append(f"{where}: definition contains the word")
        hits = len(re.findall(re.escape(key), e["sentence"].lower()))
        if hits != 1:
            problems.append(f"{where}: sentence contains the word {hits} times, expected 1")
        for k in KINDS:
            if not (AUDIO / f"{s}_{k}.mp3").exists():
                problems.append(f"{where}: missing audio/{s}_{k}.mp3")

    expected = {f"{s}_{k}.mp3" for s in slugs for k in KINDS}
    for f in sorted(AUDIO.glob("*.mp3")):
        if f.name not in expected:
            problems.append(f"orphan clip (no matching word): audio/{f.name}")

    size = sum(f.stat().st_size for f in AUDIO.glob("*.mp3")) / 1e6
    print(f"{count} words, {len(list(AUDIO.glob('*.mp3')))} clips, {size:.1f} MB of audio")
    for p in problems:
        print("  - " + p)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
