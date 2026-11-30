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

FORMAT (tab separated, one line, 8 fields)
------------------------------------------
    VERB  id  from  to  re  ts          body                      sig
    ASK   q12 w1    w2  -   1764500000  need price list for EU    9f2c...(32 hex)

  re  = id this message answers, or "-"      ts  = UNIX seconds when it was made
  sig = first 32 hex chars (128 bits) of HMAC-SHA256 over every other field.
  The key comes from a key FILE (--key-file) or the AGENT_MSG_KEY environment variable.
  --key exists for tests only: command-line arguments are visible in process listings.

WHAT THE SIGNATURE DOES AND DOES NOT GIVE YOU
---------------------------------------------
  * Integrity and origin: an edited line, or one signed with another key, fails.
  * FRESHNESS: `ts` is signed, and parse(..., max_age=N) rejects old lines.
  * NO REPLAY: ReplayGuard remembers (sender, id) until the line expires and rejects a
    second delivery. It is in-memory unless you give it a file; a restart with no file forgets.
  * RECIPIENT BINDING: parse(..., expect_to="w2") rejects a line meant for someone else.
  * PER-SENDER KEYS: pass keys={"w1": key1, "w2": key2}; a message is checked against the key of
    the sender it CLAIMS, so one compromised key cannot impersonate everyone. With one shared
    key (the simple mode) any key holder can claim to be any sender: say so in your threat model.
  * It still does NOT prove the sender is well behaved, and it does not authorise a verb:
    decide which sender may use which verb (for example, only the coordinator may send GO).

HONEST LIMITS
-------------
  * HMAC proves the message came from someone holding the key and was not edited. It does
    NOT prove the sender is well behaved.
  * Fewer tokens per message does not mean fewer tokens overall: agents may chat more.
  * This is a format for sanctioned, logged channels. It is not a way to hide traffic.

WORKED EXAMPLE
--------------
    $ export AGENT_MSG_KEY=a-long-random-demo-key
    $ python tools/agent_msg.py encode ASK q12 w1 w2 - "need price list for EU"
    ASK<TAB>q12<TAB>w1<TAB>w2<TAB>-<TAB>1764500000<TAB>need price list for EU<TAB>9f2c... (32 hex)
    $ python tools/agent_msg.py explain "<that line>"
    w1 asks w2 (id q12): need price list for EU   [signature ok]

Exit codes: 0 ok, 1 invalid or unsigned message, 2 bad usage.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import math
import os
import re
import sys
import time

from opacity_audit import scan_line   # shared readability tripwire

# The published verb list. Add verbs here, in code review, not at run time.
VERBS = {
    "ASK": "asks", "ANSWER": "answers", "INFO": "informs", "HOLD": "asks to wait",
    "GO": "clears to proceed", "DONE": "reports done", "ERR": "reports an error",
}
MAX_BODY = 280            # characters; forces short messages (like a directory-name limit, but readable)
MAX_LINE = 1024           # bytes; checked BEFORE splitting so a huge line is never processed
MAX_AGE = 3600            # default freshness window in seconds
MIN_KEY = 16              # shortest key accepted (characters)
SEP = "\t"
FIELD = re.compile(r"[A-Za-z0-9_.:-]{1,32}\Z")   # id / from / to / re: short, ASCII, no spaces or controls
HEX32 = re.compile(r"[0-9a-f]{32}\Z")             # a signature must be exactly this, lowercase


def _need_key(key: str) -> str:
    if not isinstance(key, str) or len(key) < MIN_KEY:
        raise ValueError(f"key must be at least {MIN_KEY} characters (use a random value, not a word)")
    return key


def _sig(fields: list[str], key: str) -> str:
    """First 32 hex chars (128 bits) of HMAC-SHA256 over the unsigned fields joined by the separator."""
    return hmac.new(_need_key(key).encode(), SEP.join(fields).encode(), hashlib.sha256).hexdigest()[:32]


def _check_fields(verb: str, mid: str, frm: str, to: str, re_id: str, ts: str, body: str) -> None:
    """ONE validator used by both make() and parse(), so a line that cannot be made cannot be accepted."""
    if verb not in VERBS:
        raise ValueError(f"unknown verb {verb!r}; allowed: {', '.join(VERBS)}")
    for name, f in (("id", mid), ("from", frm), ("to", to)):
        if not FIELD.match(f):
            raise ValueError(f"bad {name} {f!r}: 1-32 characters from A-Z a-z 0-9 _ . : -")
    if re_id != "-" and not FIELD.match(re_id):
        raise ValueError(f"bad re {re_id!r}: an id or '-'")
    if not ts.isdigit() or len(ts) > 12:
        raise ValueError("bad timestamp")
    if not body.strip():
        raise ValueError("empty body")
    if len(body) > MAX_BODY:
        raise ValueError(f"body is {len(body)} chars; limit is {MAX_BODY}")
    if any(ord(c) < 32 or ord(c) == 127 for c in body):
        raise ValueError("body contains control characters")
    flags = scan_line(body)
    if flags:
        raise ValueError(f"body is not readable ({flags[0][0]}): encoded or hidden content is not allowed")


def _key_for(keys, sender: str) -> str:
    """Pick the key: a single shared string, or a per-sender mapping (unknown sender = reject)."""
    if isinstance(keys, dict):
        if sender not in keys:
            raise ValueError(f"no key for sender {sender!r}")
        return keys[sender]
    return keys


def make(verb: str, mid: str, frm: str, to: str, re_id: str, body: str, key, ts: int | None = None) -> str:
    """Build one signed line. Raises ValueError if anything is unreadable or out of policy."""
    body = body.replace(SEP, " ").replace("\n", " ").replace("\r", " ").strip()
    stamp = str(int(time.time() if ts is None else ts))
    _check_fields(verb, mid, frm, to, re_id, stamp, body)
    fields = [verb, mid, frm, to, re_id, stamp, body]
    return SEP.join(fields + [_sig(fields, _key_for(key, frm))])


class ReplayGuard:
    """Rejects a (sender, id) pair seen before, until it is too old to be accepted anyway.

    In memory by default. Pass a file path to survive restarts (one 'sender id ts' line each).
    """

    def __init__(self, path: str | None = None):
        self.seen: dict[tuple[str, str], int] = {}
        self.path = path
        if path and os.path.exists(path):
            for ln in open(path, encoding="utf-8"):
                parts = ln.split()
                if len(parts) == 3 and parts[2].isdigit():
                    self.seen[(parts[0], parts[1])] = int(parts[2])

    def check(self, sender: str, mid: str, ts: int, now: int, max_age: float) -> None:
        self.seen = {k: v for k, v in self.seen.items() if now - v <= max_age}   # forget expired
        if (sender, mid) in self.seen:
            raise ValueError(f"replay: {sender}/{mid} was already delivered")
        self.seen[(sender, mid)] = ts
        if self.path:
            with open(self.path, "a", encoding="utf-8") as fh:
                fh.write(f"{sender} {mid} {ts}\n")


def parse(line: str, key, *, expect_to: str | None = None, max_age: int | None = MAX_AGE,
          guard: ReplayGuard | None = None, now: int | None = None) -> dict:
    """Parse and verify one line. Raises ValueError on any problem (never guesses).

    key        shared key string, or {sender: key}
    expect_to  reject lines addressed to someone else
    max_age    reject lines older than this many seconds (and lines from the future); None disables
    guard      a ReplayGuard to reject second deliveries
    """
    if len(line.encode("utf-8", "replace")) > MAX_LINE:
        raise ValueError("line too long")
    parts = line.rstrip("\n").split(SEP)
    if len(parts) != 8:
        raise ValueError(f"expected 8 fields, got {len(parts)}")
    fields, sig = parts[:7], parts[7]
    verb, mid, frm, to, re_id, ts, body = fields
    _check_fields(verb, mid, frm, to, re_id, ts, body)       # same policy as make()
    if not HEX32.match(sig):                                 # also stops non-ASCII crashing compare_digest
        raise ValueError("bad signature format")
    if not hmac.compare_digest(sig, _sig(fields, _key_for(key, frm))):   # constant-time compare
        raise ValueError("bad signature")
    t, clock = int(ts), int(time.time() if now is None else now)
    if max_age is not None and not (-60 <= clock - t <= max_age):        # 60 s tolerance for clock skew
        raise ValueError("stale or future-dated message")
    if expect_to is not None and to != expect_to:
        raise ValueError(f"addressed to {to!r}, not {expect_to!r}")
    if guard is not None:
        guard.check(frm, mid, t, clock, max_age if max_age is not None else float('inf'))   # no expiry when freshness is off
    return {"verb": verb, "id": mid, "from": frm, "to": to, "re": re_id, "ts": t, "body": body}


def explain(msg: dict) -> str:
    """Plain-language rendering for a human reviewer (fields are already validated plain text)."""
    re_part = "" if msg["re"] == "-" else f" (re {msg['re']})"
    return f"{msg['from']} {VERBS[msg['verb']]} {msg['to']} (id {msg['id']}){re_part}: {msg['body']}"


def load_key(args) -> str | None:
    """Key from --key-file, else $AGENT_MSG_KEY, else --key (tests only; visible in process lists)."""
    if getattr(args, "key_file", None):
        return open(args.key_file, encoding="utf-8").read().strip()
    return os.environ.get("AGENT_MSG_KEY") or getattr(args, "key", None)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Compact signed agent messages.")
    ap.add_argument("--key-file", help="file holding the shared key (preferred)")
    ap.add_argument("--key", help="key on the command line (tests only: visible in `ps`)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("encode")
    for n in ("verb", "id", "frm", "to", "re", "body"):
        e.add_argument(n)
    x = sub.add_parser("explain")
    x.add_argument("line")
    x.add_argument("--max-age", type=int, default=MAX_AGE)
    x.add_argument("--expect-to")
    a = ap.parse_args(argv)
    try:
        key = load_key(a)
    except OSError as err:
        print(f"agent_msg: {err}", file=sys.stderr)
        return 2
    if not key:
        print("agent_msg: set AGENT_MSG_KEY, or pass --key-file", file=sys.stderr)
        return 2
    try:
        if a.cmd == "encode":
            print(make(a.verb, a.id, a.frm, a.to, a.re, a.body, key))
        else:
            print(explain(parse(a.line, key, expect_to=a.expect_to, max_age=a.max_age)) + "   [signature ok]")
    except ValueError as err:
        print(f"agent_msg: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
