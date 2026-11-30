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

  hexbytes  8+ consecutive two-digit hex tokens ("65 78 66 69 ...")
  chunked   3+ consecutive base64-looking chunks that decode once joined ("ZXhm aWx0 cmF0 ...")
  escapes   4+ percent-escapes or HTML numeric references anywhere on the line, even if separated
            ("%68/%74/%74/%70", "&#104;&#116;&#116;&#112;")

HOW TO READ THE RESULT (important)
----------------------------------
  * A flag is a prompt to LOOK, not proof of wrongdoing: hashes, UUIDs and legitimate encoded
    attachments trigger it. Use --allow to ignore known-good patterns (regex, repeatable).
  * NO FLAG MEANS "NOTHING OBVIOUS FOUND", NOT "SAFE". These are cheap heuristics. A determined
    sender can hide meaning in ways no pattern list catches (word choice, ROT13, base32,
    acrostics, synonyms). Use this as a tripwire next to logging and human review, never alone.
  * Rates are not measured. Do not quote a false-positive or false-negative figure for it.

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
import collections
import math
import pathlib
import re
import sys
import unicodedata

B64 = re.compile(r"[A-Za-z0-9+/]{24,}={0,2}")
HEX = re.compile(r"\b[0-9a-fA-F]{24,}\b")
PCT = re.compile(r"(?:%[0-9A-Fa-f]{2}){3,}")
LONG = re.compile(r"\S{20,}")
HEXBYTES = re.compile(r"(?:\b[0-9a-fA-F]{2}\b[ ,:]+){7,}\b[0-9a-fA-F]{2}\b")
CHUNK = re.compile(r"(?:\b[A-Za-z0-9+/]{4,16}={0,2}(?: |$)){3,}")
PCT_ANY = re.compile(r"%[0-9A-Fa-f]{2}")
HTML_REF = re.compile(r"&#(?:x[0-9A-Fa-f]{1,6}|[0-9]{1,7});")
# Invisible characters outside the Cf/Cc categories: variation selectors, Braille blank, Hangul fillers.
INVISIBLE = {"\u2800", "\u3164", "\uffa0", "\u115f", "\u1160"}
ID_LIKE = re.compile(r"^(?=.*\d)(?=.*[A-Z])[A-Za-z0-9_\-]{8,}$")


def entropy(s: str) -> float:
    """Shannon entropy in bits per character. English words ~3-4; random base64 ~5.5-6."""
    if not s:
        return 0.0
    counts = collections.Counter(s)                # one pass; s.count() per char was quadratic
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
    line = line.rstrip("\r")                 # a CRLF line ending is not hidden content; an interior CR is
    for pat in allow or []:
        line = pat.sub("", line)
    # Unicode spaces (NBSP, thin space ...) can split a blob into short pieces that dodge the
    # length thresholds. They are legitimate in typography, so do not flag them: treat them as a space.
    line = "".join(" " if unicodedata.category(c) == "Zs" else c for c in line)
    flags: list[tuple[str, str]] = []
    for m in B64.finditer(line):
        # Plain words and snake_case paths can look base64-ish; require mixed case or digits.
        chunk = m.group(0)
        mixed = any(c.isdigit() or c in "+/=" for c in chunk)
        # CamelCaseIdentifiers are all letters and decode "cleanly" too; only flag pure-letter runs
        # whose letters are spread like random data (entropy), not like words.
        if (mixed or entropy(chunk) > 4.4) and _decodes(chunk):
            flags.append(("base64", chunk[:60]))
    for m in HEX.finditer(line):
        flags.append(("hex", m.group(0)[:60]))
    for m in PCT.finditer(line):
        flags.append(("percent", m.group(0)[:60]))
    if any((unicodedata.category(c) in ("Cf", "Cc") and c not in "\t\n") or c in INVISIBLE
           or 0xFE00 <= ord(c) <= 0xFE0F or 0xE0100 <= ord(c) <= 0xE01EF or c == "\ufffd" for c in line):
        flags.append(("hidden", "zero-width, control, variation-selector or undecodable characters"))
    m = HEXBYTES.search(line)
    if m:
        flags.append(("hexbytes", m.group(0)[:60]))
    m = CHUNK.search(line)
    if m and not any(f[0] == "base64" for f in flags):
        joined = re.sub(r"[ ]", "", m.group(0))
        if len(joined) >= 24 and (any(c.isdigit() or c in "+/=" for c in joined)) and _decodes(joined.rstrip("=")):
            flags.append(("chunked", m.group(0)[:60]))
    if len(HTML_REF.findall(line)) >= 4:
        flags.append(("escapes", line.strip()[:60]))            # &#104;&#116;... numeric character references
    if len(PCT_ANY.findall(line)) >= 4 and not any(f[0] == "percent" for f in flags):
        flags.append(("escapes", line.strip()[:60]))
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
    pats = [re.compile(p) for p in (allow or [])]   # re.error is turned into exit 2 by main()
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
    try:
        hits = scan(text, a.allow)
    except re.error as e:
        print(f"opacity_audit: bad --allow regex: {e}", file=sys.stderr)
        return 2
    for i, flag, ex in hits:
        safe = "".join(c if c.isprintable() else "\u00b7" for c in ex)   # never echo control characters to a terminal
        print(f"line {i:<4} [{flag:<7}] {safe}")
    nlines = len(text.split("\n"))
    flagged = len({h[0] for h in hits})
    print(f"{flagged} flagged of {nlines} line(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
