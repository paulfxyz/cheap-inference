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
    text = pathlib.Path(a.file).read_text(encoding="utf-8")

    parts = ["# Compression decision\n"]
    parts.append(section("1. Encodings (cryptic = costly)", capture(codec_cost.main, a.file)))

    clipped = telegraph.telegraph(text, 2)
    saved_tok = (len(text) - len(clipped)) // 4
    parts.append(section("2. Telegraphic prose", f"~{saved_tok} tokens saved per request (estimate, level 2)"))

    cb = codebook.analyse(text, a.requests, a.legend_cached)
    parts.append(section("3. Aliases for repeated strings",
                         f"{cb['candidates']} candidate(s); net ~{cb['net_total']:,} tokens over {a.requests} requests"))

    total_saved = saved_tok + max(0, cb["net_per_request"])
    roi = compress_roi.net(total_saved, a.output_delta, a.in_price, a.out_price)
    verdict = ("saves" if roi["net"] > 0 else "LOSES") + f" ~{abs(roi['net']):.0f} price-units x tokens/1M per request"
    parts.append(section("4. Net money", f"input saved ~{total_saved} tok, output change {a.output_delta:+g} tok -> {verdict}\n"
                         f"break-even: output may grow by at most {roi['break_even_output_growth']:.0f} tokens"))
    parts.append("**Rule:** run `tools/eval_gate.py` on your own cases before shipping any of this. "
                 "Never compress the user's question or safety instructions.\n")
    print("\n".join(parts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
