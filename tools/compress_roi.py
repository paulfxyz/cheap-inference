#!/usr/bin/env python3
"""
compress_roi.py - does compressing INPUT or OUTPUT actually lower the bill? Net, in money.

THE TRAP THIS TOOL EXISTS FOR
-----------------------------
Output tokens usually cost several times more than input tokens. So a trick that trims
200 input tokens but makes the model write 100 extra output tokens can cost MORE:
    saved  = 200 x input_price
    extra  = 100 x output_price     (with output 5x dearer:  200 x p  vs  500 x p)
A large public study of clipped language (see docs/18) measured exactly this failure for
INPUT compression on short-answer tasks, and measured real savings for OUTPUT compression.
Your numbers may differ, so this tool takes YOUR prices and YOUR measured growth.

MODES
-----
  input   you shrink the prompt by --saved-input tokens per request. You say how many
          output tokens you expect the answer to GROW or SHRINK (--output-delta, may be negative).
  output  you ask for terser answers: --output-delta is negative (e.g. -120).

It prints net money per request, over --requests, and the BREAK-EVEN: the largest output
growth you can tolerate before the input saving is gone.

WORKED EXAMPLE
--------------
    $ python tools/compress_roi.py --saved-input 300 --output-delta 40 --in-price 1 --out-price 5 --requests 1000
    input saving   : 300 tok -> 0.000300
    output change  : +40 tok -> +0.000200
    net per request: 0.000100 (saves)   over 1000 requests: 0.100000
    break-even     : output may grow by at most 60 tokens before this loses money

Prices are per 1,000,000 tokens in whatever currency you use; every printed amount is in that
same currency (price x tokens / 1,000,000). None are shipped here.
Exit codes: 0 saves or neutral, 1 LOSES money (so scripts can gate on it), 2 invalid input.
"""
from __future__ import annotations

import argparse
import math
import sys


def net(saved_input: float, output_delta: float, in_price: float, out_price: float,
        cached_share: float = 0.0, cache_price: float | None = None) -> dict:
    """Net saving per request in 'price units per million tokens' (divide by 1e6 for money).

    cached_share is the fraction of the saved input that would have been billed at the
    cached price (cache_price). Input saved from a CACHED prefix is worth less.
    """
    eff_in = in_price * (1 - cached_share) + (cache_price if cache_price is not None else in_price) * cached_share
    gain = saved_input * eff_in
    cost = output_delta * out_price                    # positive delta = extra spend
    n = gain - cost
    # Break-even output growth: gain == extra_out * out_price
    be = gain / out_price if out_price > 0 else float("inf")
    return {"gain": gain, "cost": cost, "net": n, "break_even_output_growth": be}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Net money effect of compressing input or output.")
    ap.add_argument("--mode", choices=("input", "output"), default="input")
    ap.add_argument("--saved-input", type=float, default=0.0, help="input tokens saved per request")
    ap.add_argument("--output-delta", type=float, default=0.0, help="output tokens added (+) or removed (-) per request")
    ap.add_argument("--in-price", type=float, required=True, help="input price per 1M tokens")
    ap.add_argument("--out-price", type=float, required=True, help="output price per 1M tokens")
    ap.add_argument("--cached-share", type=float, default=0.0, help="share of saved input that was cached (0-1)")
    ap.add_argument("--cache-price", type=float, help="cached input price per 1M tokens")
    ap.add_argument("--requests", type=int, default=1)
    a = ap.parse_args(argv)
    if a.mode == "output" and a.saved_input:
        print("note: in output mode --saved-input is normally 0", file=sys.stderr)
    nums = [a.saved_input, a.output_delta, a.in_price, a.out_price, a.cached_share] + ([a.cache_price] if a.cache_price is not None else [])
    if not all(math.isfinite(x) for x in nums) or min(a.in_price, a.out_price) < 0 or not 0 <= a.cached_share <= 1 \
            or a.requests < 1 or (a.cache_price is not None and a.cache_price < 0):
        print("compress_roi: prices must be finite and >= 0, --cached-share in [0, 1], --requests >= 1", file=sys.stderr)
        return 2
    r = net(a.saved_input, a.output_delta, a.in_price, a.out_price, a.cached_share, a.cache_price)
    M = 1_000_000                                   # prices are per million tokens
    print(f"input saving   : {a.saved_input:g} tok -> {r['gain'] / M:.6f}")
    print(f"output change  : {a.output_delta:+g} tok -> {r['cost'] / M:+.6f}")
    verdict = "saves" if r["net"] > 0 else ("neutral" if r["net"] == 0 else "LOSES")
    print(f"net per request: {r['net'] / M:.6f} ({verdict})   over {a.requests} requests: {r['net'] * a.requests / M:.6f}")
    if a.saved_input:
        be = r["break_even_output_growth"]
        # floor, never round up: rounding 1.6 up to 2 would advertise a growth that already loses money
        print("break-even     : output is free, so no growth limit" if be == float("inf")
              else f"break-even     : output may grow by at most {math.floor(be)} tokens before this loses money")
    return 1 if r["net"] < 0 else 0


if __name__ == "__main__":
    sys.exit(main())
