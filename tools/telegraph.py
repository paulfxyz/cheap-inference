#!/usr/bin/env python3
"""
telegraph.py - shorten prose into telegraphic style WITHOUT touching the parts that carry meaning.

WHY THIS EXISTS
---------------
Some text is read by a model on every request (guides, rules, templates). Filler words
in it are paid for again and again. Telegraphic style ("check links before commit"
instead of "Please make sure that you always check the links before you commit")
keeps the instruction and drops the packaging.

READ THIS BEFORE USING IT ON PROMPTS
------------------------------------
Research on clipped language (see docs/18) found two opposite results:
  * Clipping the OUTPUT the model writes usually saves money.
  * Clipping the INPUT often saves little, can make answers LONGER, and can cost accuracy.
So this tool is for STATIC, CACHEABLE, REUSED text you have reviewed by eye, not for the
user's question and not for anything you will not re-read. It prints the saving AND a
reminder to gate the change (tools/eval_gate.py). It never promises quality.

WHAT IT NEVER TOUCHES (the guards)
----------------------------------
  * fenced code blocks and `inline code`
  * "quoted strings" and URLs
  * numbers and anything containing a digit
  * negations: not, no, never, cannot, don't, won't ... (dropping one flips a rule)
  * lines starting with '#' or '|' (headings and tables) are only whitespace-trimmed

LEVELS
------
  1  remove filler phrases ("please note that", "in order to" -> "to", "basically" ...)
  2  level 1 + drop articles (a, an, the) and a few empty auxiliaries (just, really)

WORKED EXAMPLE
--------------
    $ printf 'Please note that you should always check the links in order to avoid the broken ones. Never push to main.\\n' | python tools/telegraph.py --level 2 -
    always check links to avoid broken ones. Never push to main.
    # telegraph: ~26 -> ~15 tokens (42% fewer, estimate). Gate this change with eval_gate.py.

Exit codes: 0 ok, 2 bad input.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

# Filler phrases, longest first so "in order to" wins over "in order". (pattern, replacement)
FILLERS = [
    (r"please note that\s+", ""), (r"it is important to note that\s+", ""),
    (r"make sure (that )?you\s+", ""), (r"make sure to\s+", ""),
    (r"you should\s+", ""), (r"you must\s+", ""), (r"you need to\s+", ""),
    (r"in order to\b", "to"), (r"due to the fact that\b", "because"),
    (r"at this point in time\b", "now"), (r"a number of\b", "several"),
    (r"\bbasically,?\s*", ""), (r"\bessentially,?\s*", ""), (r"\bplease\s+", ""),
    (r"\bkindly\s+", ""),
]
# Level 2 extras: words that rarely carry a rule. Negations are NOT in this list on purpose.
ARTICLES = re.compile(r"\b(a|an|the)\s+", re.IGNORECASE)
EMPTY = re.compile(r"\b(just|really|very|simply|actually)\s+", re.IGNORECASE)

# A "protected" span is copied through untouched. Order matters: fenced code first.
PROTECTED = re.compile(
    r"(```.*?```"                    # fenced code
    r"|`[^`\n]*`"                    # inline code
    r"|\"[^\"\n]*\""                 # double-quoted string
    r"|https?://\S+"                 # URL
    r"|\b\w*\d\w*\b"                 # any word containing a digit
    r"|\b(?:not|no|never|cannot|can't|don't|doesn't|won't|isn't|aren't|without|only|unless)\b)",
    re.IGNORECASE | re.DOTALL,
)


def _squeeze(segment: str, level: int) -> str:
    """Apply the filler/article rules to ONE unprotected stretch of text."""
    for pat, rep in FILLERS:
        segment = re.sub(pat, rep, segment, flags=re.IGNORECASE)
    if level >= 2:
        segment = ARTICLES.sub("", segment)
        segment = EMPTY.sub("", segment)
    return segment


def telegraph(text: str, level: int = 1) -> str:
    """Return `text` in telegraphic style. Protected spans pass through unchanged."""
    out_lines = []
    for line in text.split("\n"):
        # Headings and table rows keep their shape: only trim trailing spaces.
        if line.lstrip().startswith(("#", "|")):
            out_lines.append(line.rstrip())
            continue
        pieces, pos = [], 0
        for m in PROTECTED.finditer(line):
            pieces.append(_squeeze(line[pos:m.start()], level))   # text before the guard
            pieces.append(m.group(0))                              # the guarded span, verbatim
            pos = m.end()
        pieces.append(_squeeze(line[pos:], level))
        new = re.sub(r"[ \t]{2,}", " ", "".join(pieces)).strip()
        out_lines.append(new)
    return "\n".join(out_lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Telegraphic rewrite with guards for code, numbers and negations.")
    ap.add_argument("file", help="file to read, or - for stdin")
    ap.add_argument("--level", type=int, choices=(1, 2), default=1)
    a = ap.parse_args(argv)
    try:
        src = sys.stdin.read() if a.file == "-" else pathlib.Path(a.file).read_text(encoding="utf-8")
    except OSError as e:
        print(f"telegraph: {e}", file=sys.stderr)
        return 2
    out = telegraph(src, a.level)
    print(out)
    before, after = len(src) // 4, len(out) // 4
    pct = 100 - round(100 * after / max(1, before))
    print(f"# telegraph: ~{before} -> ~{after} tokens ({pct}% fewer, estimate). Gate this change with eval_gate.py.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
