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
    python workflows/agent_protocol_audit.py examples/agent-messages.sample.log

Exit code: 0 all lines valid and readable, 1 otherwise.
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
    ap.add_argument("--key", default=os.environ.get("AGENT_MSG_KEY"))
    a = ap.parse_args(argv)
    if not a.key:
        print("agent_protocol_audit: set AGENT_MSG_KEY or pass --key", file=sys.stderr)
        return 2
    lines = [l for l in pathlib.Path(a.log).read_text(encoding="utf-8", errors="replace").split("\n") if l.strip()]
    ok, problems, opaque = 0, collections.Counter(), []
    lengths = []
    for i, line in enumerate(lines, 1):
        flags = opacity_audit.scan_line(line)
        if flags:
            opaque.append(f"line {i}: {flags[0][0]}")
        try:
            msg = agent_msg.parse(line, a.key)
            ok += 1
            lengths.append(len(msg["body"]))
        except ValueError as e:
            problems[str(e).split(" (")[0]] += 1
    summary = [f"messages: {len(lines)}   valid and signed: {ok}   invalid: {len(lines) - ok}   unreadable lines: {len(opaque)}"]
    if lengths:
        summary.append(f"average body length: {sum(lengths) / len(lengths):.0f} chars (limit {agent_msg.MAX_BODY})")
    print("# Agent protocol audit\n")
    print(section("Summary", "\n".join(summary)))
    print(section("Why lines were rejected", "\n".join(f"{n} x {why}" for why, n in problems.most_common()) or "none"))
    print(section("Unreadable content", "\n".join(opaque) or "none"))
    return 0 if ok == len(lines) and not opaque else 1


if __name__ == "__main__":
    sys.exit(main())
