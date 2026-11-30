#!/usr/bin/env python3
"""
codec_cost.py - why "cryptic" encodings cost MORE tokens, not fewer.

THE COMMON MISTAKE
------------------
"Encode it so it is shorter" works for BYTES. Models are billed in TOKENS, and a tokenizer
is trained on natural text. Common words are one token each; random-looking strings
(base64, hex, percent-escapes, compressed-then-encoded bytes) get chopped into many short
pieces. So a text that is 40% fewer characters after compression can still be several times
MORE tokens after the bytes are made printable.

WHAT THIS TOOL DOES
-------------------
Takes a text, builds several encodings of it and prints characters and ESTIMATED tokens for each:
  plain, telegraphic (telegraph.py level 2), base64, hex, percent-escaped, gzip+base64.

HONESTY ABOUT THE NUMBERS
-------------------------
The token figures are PLANNING ASSUMPTIONS (chars per token), not measurements of your
tokenizer:  prose 4.0 (the repository default), base64 1.6, hex 1.8, percent 2.0.
The assumptions are deliberately on the generous side for the encodings. The DIRECTION is
robust (printable-encoded bytes tokenize badly); the exact ratio is not. Replace the
assumptions with a real count from your provider with --ratios, or run token_calibrate.py.

WORKED EXAMPLE
--------------
    $ python tools/codec_cost.py notes.md
    encoding         chars   ~tokens  vs plain
    plain            27878      6970     1.00x
    telegraphic      27020      6755     0.97x
    base64           37256     23285     3.34x
    hex              55880     31044     4.45x
    percent          42620     21310     3.06x
    gzip+base64      13936      8710     1.25x
    verdict (under the stated ratios): cheaper than plain: telegraphic; costlier: base64, hex, percent, gzip+base64. Re-check with your tokenizer.
    (output for this repository's README.md; telegraphic saves little on Markdown with many guards)

Exit codes: 0 ok, 2 bad input (missing file, bad --ratios, empty input).
"""
from __future__ import annotations

import argparse
import base64
import gzip
import json
import pathlib
import sys

from telegraph import telegraph

# Planning assumptions: characters per token. Override with --ratios '{"base64": 2.2}'.
RATIOS = {"plain": 4.0, "telegraphic": 4.0, "base64": 1.6, "hex": 1.8, "percent": 2.0, "gzip+base64": 1.6}


def _percent(raw: bytes) -> str:
    """Percent-escape every byte except unreserved ASCII (so plain English with spaces and punctuation grows, a single word does not) (what URL encoders do). Hand-written
    so this tool imports no urllib: the repository promises its tools import no network modules."""
    keep = set(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
    return "".join(chr(b) if b in keep else f"%{b:02X}" for b in raw)


def encodings(text: str) -> dict[str, str]:
    raw = text.encode("utf-8")
    return {
        "plain": text,
        "telegraphic": telegraph(text, 2),
        "base64": base64.b64encode(raw).decode(),
        "hex": raw.hex(),
        "percent": _percent(raw),
        "gzip+base64": base64.b64encode(gzip.compress(raw, 9)).decode(),
    }


def check_ratios(ratios) -> dict[str, float]:
    """Validate --ratios: a mapping of KNOWN encoding names to finite positive numbers."""
    if ratios is None:
        return {}
    if not isinstance(ratios, dict):
        raise ValueError("--ratios must be a JSON object")
    for k, v in ratios.items():
        if k not in RATIOS:
            raise ValueError(f"unknown encoding {k!r}; known: {', '.join(RATIOS)}")
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 < v < float("inf"):
            raise ValueError(f"ratio for {k!r} must be a finite number > 0")
    return ratios


def table(text: str, ratios: dict[str, float] | None = None) -> list[dict]:
    r = {**RATIOS, **check_ratios(ratios)}
    rows = []
    for name, enc in encodings(text).items():
        tokens = round(len(enc) / r[name])
        rows.append({"encoding": name, "chars": len(enc), "tokens": tokens})
    base = rows[0]["tokens"]
    for row in rows:
        row["vs_plain"] = row["tokens"] / base if base else None     # None = empty input, no baseline
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Estimated token cost of several encodings of one text.")
    ap.add_argument("file")
    ap.add_argument("--ratios", help="JSON object overriding chars-per-token, e.g. '{\"base64\": 2.2}'")
    a = ap.parse_args(argv)
    try:
        text = pathlib.Path(a.file).read_text(encoding="utf-8")
        ratios = json.loads(a.ratios) if a.ratios else None
        rows = table(text, ratios)
    except (OSError, ValueError) as e:                 # json.JSONDecodeError is a ValueError
        print(f"codec_cost: {e}", file=sys.stderr)
        return 2
    if rows[0]["tokens"] == 0:
        print("codec_cost: empty input, nothing to compare", file=sys.stderr)
        return 2
    print(f"{'encoding':<14}{'chars':>8}{'~tokens':>10}{'vs plain':>10}")
    for r in rows:
        print(f"{r['encoding']:<14}{r['chars']:>8}{r['tokens']:>10}{r['vs_plain']:>9.2f}x")
    cheaper = [r["encoding"] for r in rows[1:] if r["vs_plain"] < 1]
    costlier = [r["encoding"] for r in rows[1:] if r["vs_plain"] > 1]
    print(f"verdict (under the stated ratios): cheaper than plain: {', '.join(cheaper) or 'none'}; "
          f"costlier: {', '.join(costlier) or 'none'}. Re-check with your tokenizer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
