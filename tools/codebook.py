#!/usr/bin/env python3
"""
codebook.py - give long, REPEATED strings a short alias, and say honestly whether it pays.

THE IDEA
--------
If "/srv/customers/eu-west/invoices/archive" appears 40 times in a prompt, an alias like
"§a" can stand in for it, with a LEGEND ("§a = /srv/customers/...") listed once. That is
a real, lossless, human-readable compression. It is also the honest core of what any
shared "shorthand" between agents is: a codebook everybody can read.

WHEN IT LOSES
-------------
  * The legend costs tokens. With few repeats the legend is bigger than the saving.
  * If the legend is NOT in a cached prefix it is paid on every request.
  * Aliases are odd strings; a model may copy one wrongly. Decode is exact (see below),
    but check the model's use of aliases in a sample before relying on them.
  * Short strings (under ~12 chars) are rarely worth an alias. min_len defaults to 12.
So `analyse()` computes the NET saving after paying for the legend and says so.

LOSSLESS BY CONSTRUCTION
------------------------
Only whole "words" (bounded by non-word characters) are replaced, and the alias prefix
character (§) must not already occur in the text; otherwise the tool refuses. So
decode(encode(x)) == x always holds (tested).

WORKED EXAMPLE
--------------
    $ python tools/codebook.py notes.md --requests 100
    candidates: 1   chars saved per request: 111   legend: 49 chars
    net tokens saved over 100 request(s): ~1,550 (pays; legend paid every request)
    legend:
    §a = /srv/customers/eu-west/invoices/archive

Exit codes: 0 ok, 2 refused (prefix already present or bad input).
"""
from __future__ import annotations

import argparse
import collections
import pathlib
import re
import sys

PREFIX = "§"                       # alias marker; must not appear in the source text
WORD = re.compile(r"[\w./:\\@-]+")  # path-like "words": letters, digits, / . : \ @ -


def _alias(n: int) -> str:
    """0 -> §a, 1 -> §b, ... 26 -> §aa. Letters only, so decode's greedy match is safe."""
    s = ""
    n += 1
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(97 + r) + s
    return PREFIX + s


def find_candidates(text: str, min_len: int = 12, min_count: int = 3, ratio: float = 4.0) -> list[tuple[str, str, int, float]]:
    """Return [(string, alias, count, net_tokens)] for strings worth aliasing, best first.

    Aliases are handed out ONCE, in final order (biggest gross saving first), so the alias
    length used in the maths is the alias length actually written. A string is kept only if
        net = (count * (len(string) - len(alias)) - legend_line) / ratio  > 0
    where the legend line is "<alias> = <string>\n".
    """
    counts = collections.Counter(w for w in WORD.findall(text) if len(w) >= min_len and c_ok(w))
    ranked = sorted(((w, c) for w, c in counts.items() if c >= min_count), key=lambda t: -(t[1] * len(t[0])))
    out = []
    for w, c in ranked:
        alias = _alias(len(out))
        net = (c * (len(w) - len(alias)) - (len(alias) + len(w) + 4)) / ratio
        if net > 0:
            out.append((w, alias, c, net))
    return out


def c_ok(word: str) -> bool:
    """A word must not itself look like an alias (it cannot contain the prefix by construction)."""
    return PREFIX not in word


def encode(text: str, min_len: int = 12, min_count: int = 3) -> tuple[str, dict[str, str]]:
    """Replace repeated words by aliases in ONE pass. Returns (encoded_text, {alias: original}).

    One pass over the ORIGINAL text (not repeated rescans) means an alias can never be
    re-replaced by a later rule, even with a tiny min_len.
    """
    if PREFIX in text:
        raise ValueError(f"text already contains {PREFIX!r}; refusing to encode (decode would be ambiguous)")
    cands = find_candidates(text, min_len, min_count)
    to_alias = {w: alias for w, alias, _, _ in cands}
    book = {alias: w for w, alias, _, _ in cands}
    enc = WORD.sub(lambda m: to_alias.get(m.group(0), m.group(0)), text)
    return enc, book


def decode(text: str, book: dict[str, str]) -> str:
    """Exact inverse of encode(). Greedy alias match is safe because aliases are letters only
    and the encoder replaced whole WORD matches (so a letter can never directly follow an alias)."""
    return re.sub(PREFIX + r"[a-z]+", lambda m: book.get(m.group(0), m.group(0)), text)


def legend_text(book: dict[str, str]) -> str:
    return "\n".join(f"{a} = {o}" for a, o in book.items())


def analyse(text: str, requests: int = 1, legend_cached: bool = False) -> dict:
    """Net saving in estimated tokens over `requests`, counting the legend honestly."""
    enc, book = encode(text)
    saved_chars = len(text) - len(enc)
    legend_chars = len(legend_text(book)) + (len("\n---\n") if book else 0)   # what --write also adds
    per_request_net = (saved_chars - legend_chars) / 4
    legend_paid = 1 if legend_cached else requests
    total = (saved_chars / 4) * requests - (legend_chars / 4) * legend_paid
    return {"candidates": len(book), "saved_chars": saved_chars, "legend_chars": legend_chars,
            "net_per_request": round(per_request_net), "net_total": round(total), "book": book}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Alias repeated long strings and report the NET saving.")
    ap.add_argument("file")
    ap.add_argument("--requests", type=int, default=1, help="how many requests will carry this text")
    ap.add_argument("--legend-cached", action="store_true", help="legend sits in a cached prefix (paid once)")
    ap.add_argument("--write", help="write the encoded text to this file")
    a = ap.parse_args(argv)
    try:
        text = pathlib.Path(a.file).read_text(encoding="utf-8")
        r = analyse(text, a.requests, a.legend_cached)
    except (OSError, ValueError) as e:
        print(f"codebook: {e}", file=sys.stderr)
        return 2
    print(f"candidates: {r['candidates']}   chars saved per request: {r['saved_chars']}   legend: {r['legend_chars']} chars")
    verdict = "pays" if r["net_total"] > 0 else "does NOT pay"
    print(f"net tokens saved over {a.requests} request(s): ~{r['net_total']:,} ({verdict}; legend paid {'once' if a.legend_cached else 'every request'})")
    if r["book"]:
        print("legend:\n" + legend_text(r["book"]))
    if a.write:
        enc, book = encode(text)
        pathlib.Path(a.write).write_text(legend_text(book) + "\n---\n" + enc, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
