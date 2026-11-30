#!/usr/bin/env python3
"""
agent_protocol_audit.py - are your agents' messages still compact AND readable? One report.

CHAINS: agent_msg.parse (format, verbs, signature) -> opacity_audit (encoded or hidden content)
        -> size statistics

USE IT WHEN
-----------
Agents (or sub-agents) exchange messages through a log, queue or shared file. Run it
daily or in CI. It tells you: how many messages follow the published protocol, how many are
unsigned or forged, which verbs are unknown, and which lines are unreadable. A rising
"unreadable" count is the early warning the 2026 incident reports say was missing.

EXAMPLE
-------
    export AGENT_MSG_KEY=...      # the shared signing key (never put it in a prompt)
    python workflows/agent_protocol_audit.py examples/agent-messages.sample.log --max-age 0

(--max-age 0 switches the freshness check off, which the bundled sample needs because its
timestamps are fixed. Replays inside one log are always rejected.)

Exit code: 0 all lines valid (or an empty log, reported as NO TRAFFIC), 1 some line rejected, 2 bad input.
"""
from __future__ import annotations

import argparse
import collections
import os
import pathlib
import sys

from _common import section

import agent_msg, opacity_audit  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audit an agent message log.")
    ap.add_argument("log")
    ap.add_argument("--key-file", help="file holding the shared key (preferred)")
    ap.add_argument("--key", help="key on the command line (tests only)")
    ap.add_argument("--max-age", type=int, default=3600, help="seconds; 0 disables the freshness check (use for old logs)")
    ap.add_argument("--expect-to", help="flag lines addressed to anyone else")
    a = ap.parse_args(argv)
    try:
        key = agent_msg.load_key(a)
        raw = pathlib.Path(a.log).read_text(encoding="utf-8", errors="replace").split("\n")
    except OSError as e:
        print(f"agent_protocol_audit: {e}", file=sys.stderr)
        return 2
    if not key:
        print("agent_protocol_audit: set AGENT_MSG_KEY or pass --key-file", file=sys.stderr)
        return 2
    max_age = a.max_age or None
    guard = agent_msg.ReplayGuard()
    ok, problems, opaque, lengths, total = 0, collections.Counter(), [], [], 0
    for lineno, line in enumerate(raw, 1):           # physical line numbers: blank lines still count
        if not line.strip():
            continue
        total += 1
        try:
            msg = agent_msg.parse(line, key, expect_to=a.expect_to, max_age=max_age, guard=guard)
            ok += 1
            lengths.append(len(msg["body"]))
            continue
        except ValueError as e:
            problems[str(e).split(" (")[0].split(":")[0]] += 1
        # Only lines that failed the protocol are scanned whole; valid lines were already
        # body-checked by parse(), so wire metadata cannot skew the scan.
        cols = line.split(agent_msg.SEP)
        flags = opacity_audit.scan_line(cols[6] if len(cols) == 8 else line)   # body only when the shape is right
        if flags:
            opaque.append(f"line {lineno}: {flags[0][0]}")
    print("# Agent protocol audit\n")
    if total == 0:
        print(section("Summary", "NO TRAFFIC: the log is empty, so nothing was verified"))
        return 0
    summary = [f"messages: {total}   valid, signed, fresh, unique: {ok}   rejected: {total - ok}   unreadable among rejected: {len(opaque)}"]
    if lengths:
        summary.append(f"average body length: {sum(lengths) / len(lengths):.0f} chars (limit {agent_msg.MAX_BODY})")
    print(section("Summary", "\n".join(summary)))
    print(section("Why lines were rejected", "\n".join(f"{n} x {why}" for why, n in problems.most_common()) or "none"))
    print(section("Unreadable content", "\n".join(opaque) or "none"))
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main())
