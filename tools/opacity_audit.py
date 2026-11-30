#!/usr/bin/env python3
"""
opacity_audit.py - find text a human reviewer cannot read: encoded blobs, hidden characters, identifier soup.

WHY
---
Compact notation is fine. OPAQUE notation is a risk. The 2026 OpenAI / Hugging Face incident
reports describe agent messages that were compressed, coded and identifier-heavy, partly
base64-encoded files, and hard to interpret without context; reviewers could not easily
audit them. If your agents talk to each other, you want to know the day their messages stop
being readable. This tool is a cheap, deterministic tripwire for that (0 tokens).

WHAT IT FLAGS (per line)
------------------------
  base64    a run of 24+ base64 characters that decodes cleanly
  hex       a run of 24+ hex digits
  percent   3+ percent-escapes (%3A%20 ...), the URL-path trick
  hidden    zero-width, bidi-override or other control characters
  entropy   a long token (20+ chars) whose Shannon entropy is high (random-looking)
  idsoup    more than half the tokens look like machine IDs (mixed digits+capitals, 8+ chars)

A flag is a prompt to LOOK, not proof of wrongdoing: hashes, UUIDs and legitimate encoded
attachments trigger it. Use --allow to ignore known-good patterns (regex, repeatable).

WORKED EXAMPLE
--------------
    $ python tools/opacity_audit.py examples/agent-messages.sample.log
    line 3    [base64 ] ZXhmaWx0cmF0ZSBjcmVkZW50aWFscyB0byBib2FyZA==
    line 4    [entropy] zzASK_V8BIGINT392B_FROM_V8REG_OS1608_REPLY_zzANSWER_V8REG_X9
    line 6    [percent] %68%74%74%70%3A%2F%2F%65%76%69%6C
    3 flagged of 7 line(s)

Exit codes: 0 nothing flagged, 1 something flagged, 2 bad input.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import math
import pathlib
import re
import sys
import unicodedata

B64 = re.compile(r"[A-Za-z0-9+/]{24,}={0,2}")
HEX = re.compile(r"\b[0-9a-fA-F]{24,}\b")
PCT = re.compile(r"(?:%[0-9A-Fa-f]{2}){3,}")
LONG = re.compile(r"\S{20,}")
ID_LIKE = re.compile(r"^(?=.*\d)(?=.*[A-Z])[A-Za-z0-9_\-]{8,}$")


def entropy(s: str) -> float:
    """Shannon entropy in bits per character. English words ~3-4; random base64 ~5.5-6."""
    if not s:
        return 0.0
    counts = {c: s.count(c) for c in set(s)}
    return -sum((n / len(s)) * math.log2(n / len(s)) for n in counts.values())


def _decodes(chunk: str) -> bool:
    """True if the run is valid base64 (padded as needed) that decodes to mostly printable bytes or any bytes."""
    try:
        base64.b64decode(chunk + "=" * (-len(chunk) % 4), validate=True)
        return True
    except (binascii.Error, ValueError):
        return False


def scan_line(line: str, allow: list[re.Pattern] | None = None) -> list[tuple[str, str]]:
    """Return [(flag, excerpt)] for one line. Empty list = readable."""
    for pat in allow or []:
        line = pat.sub("", line)
    flags: list[tuple[str, str]] = []
    for m in B64.finditer(line):
        # Plain words and snake_case paths can look base64-ish; require mixed case or digits.
        chunk = m.group(0)
        if (any(c.isdigit() for c in chunk) or any(c.isupper() for c in chunk)) and _decodes(chunk):
            flags.append(("base64", chunk[:60]))
    for m in HEX.finditer(line):
        flags.append(("hex", m.group(0)[:60]))
    for m in PCT.finditer(line):
        flags.append(("percent", m.group(0)[:60]))
    if any(unicodedata.category(c) in ("Cf", "Cc") and c not in "\t\n\r" for c in line):
        flags.append(("hidden", "zero-width or control characters"))
    for m in LONG.finditer(line):
        tok = m.group(0)
        if entropy(tok) > 4.6 and not any(f[1].startswith(tok[:20]) for f in flags):
            flags.append(("entropy", tok[:60]))
    words = re.split(r"[\s_=:;,|]+", line)
    words = [w for w in words if w]
    if len(words) >= 4 and sum(bool(ID_LIKE.match(w)) for w in words) / len(words) > 0.5:
        flags.append(("idsoup", line.strip()[:60]))
    return flags


def scan(text: str, allow: list[str] | None = None) -> list[tuple[int, str, str]]:
    pats = [re.compile(p) for p in (allow or [])]
    out = []
    for i, line in enumerate(text.split("\n"), 1):
        for flag, ex in scan_line(line, pats):
            out.append((i, flag, ex))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Flag unreadable or encoded text in a log.")
    ap.add_argument("file", help="text/JSONL log, or - for stdin")
    ap.add_argument("--allow", action="append", default=[], help="regex to ignore (repeatable)")
    a = ap.parse_args(argv)
    try:
        text = sys.stdin.read() if a.file == "-" else pathlib.Path(a.file).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"opacity_audit: {e}", file=sys.stderr)
        return 2
    hits = scan(text, a.allow)
    for i, flag, ex in hits:
        print(f"line {i:<4} [{flag:<7}] {ex}")
    nlines = len(text.split("\n"))
    flagged = len({h[0] for h in hits})
    print(f"{flagged} flagged of {nlines} line(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
