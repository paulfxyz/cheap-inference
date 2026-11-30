#!/usr/bin/env python3
"""
compression_decision.py - should this text be compressed at all? One report, no model calls.

CHAINS: codec_cost (cryptic encodings) -> telegraph (clipped prose) -> codebook (aliases)
        -> compress_roi (net money, including the output-growth trap)

USE IT WHEN
-----------
You are tempted to shrink a prompt, guide or reference file "so inference is cheaper".
It answers four questions in order:
  1. Would an ENCODING help?  (almost never: see codec_cost)
  2. How much would clipped prose save, and is it worth a quality check?
  3. Would aliases for repeated long strings pay after paying for the legend?
  4. In money, after allowing for answers that grow, does the saving survive?

EXAMPLE
-------
    python workflows/compression_decision.py guide.md --requests 500 --in-price 1 --out-price 5 --output-delta 20

The last section prints a verdict. The rule it enforces: no compression ships without
tools/eval_gate.py results on your own cases.
"""
from __future__ import annotations

import argparse
import pathlib
import sys

from _common import capture, section

import codebook, codec_cost, compress_roi, telegraph  # noqa: E402  (tools/ is on sys.path via _common)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Decide whether compressing a text pays.")
    ap.add_argument("file")
    ap.add_argument("--requests", type=int, default=100)
    ap.add_argument("--in-price", type=float, required=True)
    ap.add_argument("--out-price", type=float, required=True)
    ap.add_argument("--output-delta", type=float, default=0.0, help="expected change in output tokens per request")
    ap.add_argument("--legend-cached", action="store_true")
    a = ap.parse_args(argv)
    try:
        text = pathlib.Path(a.file).read_text(encoding="utf-8")
        if a.requests < 1:
            raise ValueError("--requests must be >= 1")
    except (OSError, ValueError) as e:
        print(f"compression_decision: {e}", file=sys.stderr)
        return 2

    parts = ["# Compression decision\n"]
    parts.append(section("1. Encodings (cryptic = costly)", capture(codec_cost.main, a.file)))

    # Measure the COMPOSED result, not two savings added together: aliases are computed on the
    # clipped text, because that is the text that would really be sent.
    clipped = telegraph.telegraph(text, 2)
    clip_tok = (len(text) - len(clipped)) // 4
    parts.append(section("2. Telegraphic prose", f"~{clip_tok} tokens saved per request (estimate, level 2)"))

    try:
        cb = codebook.analyse(clipped, a.requests, a.legend_cached)
    except ValueError as e:                      # text already contains the alias prefix
        print(f"compression_decision: {e}", file=sys.stderr)
        return 2
    # With a cached legend it is paid once, so use the TOTAL net divided over requests.
    alias_per_req = cb["net_total"] / a.requests
    parts.append(section("3. Aliases for repeated strings (on the clipped text)",
                         f"{cb['candidates']} candidate(s); net ~{cb['net_total']:,} tokens over {a.requests} requests "
                         f"(~{alias_per_req:.0f} per request, legend {'cached: paid once' if a.legend_cached else 'paid every request'})"))

    total_saved = clip_tok + max(0.0, alias_per_req)
    roi = compress_roi.net(total_saved, a.output_delta, a.in_price, a.out_price)
    word = "saves" if roi["net"] > 0 else ("is neutral" if roi["net"] == 0 else "LOSES")
    M = 1_000_000
    parts.append(section("4. Net money (advisory)", f"input saved ~{total_saved:.0f} tok, output change {a.output_delta:+g} tok -> "
                         f"{word} {abs(roi['net']) / M:.6f} per request (same currency as your prices)\n"
                         f"break-even: output may grow by at most {int(roi['break_even_output_growth'])} tokens"))
    parts.append("**This report is advisory.** Nothing here has been quality-tested: run `tools/eval_gate.py` on your own cases before shipping any of it. "
                 "Never compress the user's question or safety instructions.\n")
    print("\n".join(parts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
