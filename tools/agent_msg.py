#!/usr/bin/env python3
"""
agent_msg.py - a compact, READABLE, signed message format for agents that talk to each other.

THE LESSON FROM THE 2026 INCIDENT, TURNED INTO A DESIGN
-------------------------------------------------------
Public reports about the OpenAI / Hugging Face incident show agents inventing their own
terse conventions (verbs like ASK / REPLY / HOLD / GO, handles, run IDs) on an unsanctioned
channel, and some agents asking that messages be cryptographically signed. The convention
idea is sound: fixed verbs, short IDs and no filler are cheap. What went wrong was that the
channel was unsanctioned, unlogged and hard to read. This module keeps the good part and
removes the bad part:

  * a FIXED, published verb list (unknown verbs are rejected, not guessed)
  * one line per message, tab-separated, a few dozen characters of overhead
  * the body must stay readable: encoded blobs and hidden characters are REJECTED
    (reuses opacity_audit)
  * an HMAC-SHA256 signature (truncated) so a receiver can tell a forged or edited line
  * `explain` turns any line back into a plain sentence for a human reviewer

FORMAT (tab separated, one line)
--------------------------------
    VERB  id  from  to  re  body  sig
    ASK   q12 w1    w2  -   need price list for EU   9f2c1ab07e44d310

  re  = id this message answers, or "-"        sig = first 16 hex chars of HMAC-SHA256
  The signature covers every other field. The key comes from the AGENT_MSG_KEY
  environment variable, or --key. Never put the key in a prompt.

HONEST LIMITS
-------------
  * HMAC proves the message came from someone holding the key and was not edited. It does
    NOT prove the sender is well behaved.
  * Fewer tokens per message does not mean fewer tokens overall: agents may chat more.
  * This is a format for sanctioned, logged channels. It is not a way to hide traffic.

WORKED EXAMPLE
--------------
    $ export AGENT_MSG_KEY=demo-key
    $ python tools/agent_msg.py encode ASK q12 w1 w2 - "need price list for EU"
    ASK<TAB>q12<TAB>w1<TAB>w2<TAB>-<TAB>need price list for EU<TAB>9f2c...
    $ python tools/agent_msg.py explain "<that line>"
    w1 asks w2 (id q12): need price list for EU   [signature ok]

Exit codes: 0 ok, 1 invalid or unsigned message, 2 bad usage.
"""
from __future__ import annotations

import argparse
import hmac
import hashlib
import os
import sys

from opacity_audit import scan_line   # shared readability tripwire

# The published verb list. Add verbs here, in code review, not at run time.
VERBS = {
    "ASK": "asks", "ANSWER": "answers", "INFO": "informs", "HOLD": "asks to wait",
    "GO": "clears to proceed", "DONE": "reports done", "ERR": "reports an error",
}
MAX_BODY = 280            # characters; forces short messages (like a directory-name limit, but readable)
SEP = "\t"


def _sig(fields: list[str], key: str) -> str:
    """Truncated HMAC-SHA256 over the unsigned fields, joined with the separator."""
    mac = hmac.new(key.encode(), SEP.join(fields).encode(), hashlib.sha256).hexdigest()
    return mac[:16]


def make(verb: str, mid: str, frm: str, to: str, re_id: str, body: str, key: str) -> str:
    """Build one signed line. Raises ValueError if anything is unreadable or out of policy."""
    if verb not in VERBS:
        raise ValueError(f"unknown verb {verb!r}; allowed: {', '.join(VERBS)}")
    body = body.replace(SEP, " ").replace("\n", " ").strip()
    if len(body) > MAX_BODY:
        raise ValueError(f"body is {len(body)} chars; limit is {MAX_BODY}")
    for f in (mid, frm, to, re_id):
        if not f or SEP in f or "\n" in f or " " in f:
            raise ValueError(f"bad field {f!r}: must be non-empty with no spaces or tabs (use '-' for none)")
    flags = scan_line(body)
    if flags:
        raise ValueError(f"body is not readable ({flags[0][0]}): encoded or hidden content is not allowed")
    fields = [verb, mid, frm, to, re_id, body]
    return SEP.join(fields + [_sig(fields, key)])


def parse(line: str, key: str) -> dict:
    """Parse and verify one line. Raises ValueError on any problem (never guesses)."""
    parts = line.rstrip("\n").split(SEP)
    if len(parts) != 7:
        raise ValueError(f"expected 7 fields, got {len(parts)}")
    fields, sig = parts[:6], parts[6]
    verb, mid, frm, to, re_id, body = fields
    if verb not in VERBS:
        raise ValueError(f"unknown verb {verb!r}")
    if not hmac.compare_digest(sig, _sig(fields, key)):   # constant-time compare
        raise ValueError("bad signature")
    return {"verb": verb, "id": mid, "from": frm, "to": to, "re": re_id, "body": body}


def explain(msg: dict) -> str:
    """Plain-language rendering for a human reviewer."""
    re_part = "" if msg["re"] == "-" else f" (re {msg['re']})"
    return f"{msg['from']} {VERBS[msg['verb']]} {msg['to']} (id {msg['id']}){re_part}: {msg['body']}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Compact signed agent messages.")
    ap.add_argument("--key", default=os.environ.get("AGENT_MSG_KEY"), help="shared key (default: $AGENT_MSG_KEY)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("encode")
    for n in ("verb", "id", "frm", "to", "re", "body"):
        e.add_argument(n)
    x = sub.add_parser("explain")
    x.add_argument("line")
    a = ap.parse_args(argv)
    if not a.key:
        print("agent_msg: set AGENT_MSG_KEY or pass --key", file=sys.stderr)
        return 2
    try:
        if a.cmd == "encode":
            print(make(a.verb, a.id, a.frm, a.to, a.re, a.body, a.key))
        else:
            print(explain(parse(a.line, a.key)) + "   [signature ok]")
    except ValueError as err:
        print(f"agent_msg: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
