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
  * fenced code (``` or ~~~, across many lines) and indented code (4 spaces or a tab) are copied
    byte for byte; indentation is kept everywhere
  * lines that contain non-English letters are passed through (the rules are English only)
  * on lines with a negation, "only" or a condition (if/when/unless/whether), the riskier
    level-2 deletions are skipped, and "you must/should" is kept: removing a modal inside a
    condition, or "just" after "not", changes the rule ("Do not just log errors")
  * "a/an" are never dropped (they carry quantity: "5 mg a day", "a few", "a little")

LEVELS
------
  1  remove filler phrases ("please note that", "in order to" -> "to", "basically" ...)
  2  level 1 + drop "the" and a few empty words (just, really), only on lines without a
     negation, "only" or a condition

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
# Only "the" is dropped: "a/an" carry quantity ("a day", "a few") so they stay.
ARTICLES = re.compile(r"\bthe\s+", re.IGNORECASE)
RISKY_LINE = re.compile(r"\b(not|no|never|cannot|nor|neither|nothing|none|only|unless|if|when|whether|except|without)\b|n['\u2019]t\b", re.IGNORECASE)
MODALS = {r"you should\s+", r"you must\s+", r"you need to\s+", r"make sure (that )?you\s+", r"make sure to\s+"}
EMPTY = re.compile(r"\b(just|really|very|simply|actually)\s+", re.IGNORECASE)

# A "protected" span is copied through untouched. Order matters: fenced code first.
PROTECTED = re.compile(
    r"(```.*?```"                    # fenced code
    r"|`[^`\n]*`"                    # inline code
    r"|\"[^\"\n]*\""                 # double-quoted string
    r"|https?://\S+"                 # URL
    r"|\b\w*\d\w*\b"                 # any word containing a digit
    r"|\b\w+n['\u2019]t\b|\b(?:not|no|never|cannot|nor|neither|nothing|none|without|only|unless)\b)",
    re.IGNORECASE | re.DOTALL,
)


def _squeeze(segment: str, level: int, risky: bool = False) -> str:
    """Apply the filler/article rules to ONE unprotected stretch of text.
    `risky` = the whole line holds a negation or condition: keep modals and skip level 2."""
    for pat, rep in FILLERS:
        if risky and pat in MODALS:
            continue
        segment = re.sub(pat, rep, segment, flags=re.IGNORECASE)
    if level >= 2 and not risky:
        segment = ARTICLES.sub("", segment)
        segment = EMPTY.sub("", segment)
    return segment


def telegraph(text: str, level: int = 1) -> str:
    """Return `text` in telegraphic style. Protected spans pass through unchanged."""
    out_lines = []
    fence = None                                   # the fence marker ("```" or "~~~") while inside one
    for line in text.split("\n"):
        stripped = line.lstrip()
        marker = stripped[:3]
        if fence:                                  # inside fenced code: copy verbatim
            out_lines.append(line)
            if marker == fence:
                fence = None
            continue
        if marker in ("```", "~~~"):               # opening fence (an unclosed fence protects the rest)
            fence = marker
            out_lines.append(line)
            continue
        if line.startswith(("    ", "\t")):          # indented code block / nested list: verbatim
            out_lines.append(line)
            continue
        if stripped.startswith(("#", "|")) or any(ord(c) > 127 and c.isalpha() for c in line):
            out_lines.append(line.rstrip())        # headings, tables, non-English: do not rewrite
            continue
        risky = bool(RISKY_LINE.search(line))
        pieces, pos = [], 0
        for m in PROTECTED.finditer(line):
            pieces.append(_squeeze(line[pos:m.start()], level, risky))   # text before the guard
            pieces.append(m.group(0))                                      # the guarded span, verbatim
            pos = m.end()
        pieces.append(_squeeze(line[pos:], level, risky))
        out_lines.append(re.sub(r"(?<=\S)[ \t]{2,}", " ", "".join(pieces)).rstrip())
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
    sys.stdout.write(out)                          # no extra newline: keep the file's own ending
    before, after = len(src) // 4, len(out) // 4
    pct = 0 if before == 0 else 100 - round(100 * after / before)
    print(f"# telegraph: ~{before} -> ~{after} tokens ({pct}% fewer, estimate). Gate this change with eval_gate.py.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
