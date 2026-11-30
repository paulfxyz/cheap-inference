#!/usr/bin/env python3
"""
build_art.py - generates every illustration used by the README (hero, section banners, diagrams).

WHY A SCRIPT
------------
The artwork is plain SVG text with CSS animations, so it renders on GitHub without any image
host, stays crisp at any size and diffs cleanly. Keeping it in a script means the numbers on the
pictures (tool count, test count, token ratios) come from the repository itself and can be
regenerated in one command when they change:

    python docs/images/build_art.py

Standard library only. The token-ratio chart imports tools/codec_cost.py so the bars are real
output of this repository, not drawn by hand. Every other number is a constant in STATS below.

DESIGN
------
Palette: ink #1D1814, orange #DA552F, cream #F4EDE4, gold #F2B134, muted #8C8077.
Animation: CSS keyframes only (they run inside <img> on GitHub). Each file also looks right
as a still frame, for readers who disable animation.
"""
from __future__ import annotations

import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))

OR, INK, CREAM, GOLD, MUTE, PANEL = "#DA552F", "#1D1814", "#F4EDE4", "#F2B134", "#8C8077", "#2A201A"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SERIF = "Georgia,'Times New Roman',serif"

# Numbers shown on the artwork. Update here, rerun the script.
STATS = {"version": "2.2.1", "tools": 40, "workflows": 10, "chapters": 18, "tips": 174, "prompts": 62, "tests": 151}


def svg(w: int, h: int, body: str, title: str, desc: str, style: str = "") -> str:
    """Wrap a body in an accessible <svg> with the shared background and CSS."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">\n'
            f'<title id="t">{title}</title><desc id="d">{desc}</desc>\n<style>{style}\n'
            f'.m{{font-family:{MONO}}} .s{{font-family:{SERIF}}} @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>\n'
            f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="#34251c"/></linearGradient>'
            f'<linearGradient id="og" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{OR}"/><stop offset="1" stop-color="{GOLD}"/></linearGradient></defs>\n'
            f'<rect width="{w}" height="{h}" rx="22" fill="url(#bg)"/>\n{body}\n</svg>\n')


def write(path: pathlib.Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


# ------------------------------------------------------------------ hero
def hero() -> str:
    rnd = random.Random(7)                         # fixed seed: the picture is reproducible
    cx = 1210                                      # funnel centre line
    top_w, bot_w, y0, y1 = 620, 110, 110, 500      # funnel top width/bottom width and y range

    def half(y: float) -> float:                   # half-width of the funnel at height y
        return (top_w + (bot_w - top_w) * (y - y0) / (y1 - y0)) / 2

    style = (".tk{animation:fall var(--t) linear infinite;opacity:.9}"
             "@keyframes fall{0%{transform:translateY(0);opacity:0}8%{opacity:.95}80%{opacity:.95}100%{transform:translateY(var(--d));opacity:0}}"
             ".ok{animation:drop 3.2s ease-in infinite;opacity:1}@keyframes drop{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(150px);opacity:0}}"
             ".glow{animation:glow 4s ease-in-out infinite}@keyframes glow{50%{opacity:.55}}"
             ".chip{animation:rise 1s ease-out both}@keyframes rise{from{transform:translateY(14px);opacity:0}to{transform:none;opacity:1}}")
    b = [f'<radialGradient id="rg" cx=".78" cy=".2" r=".7"><stop offset="0" stop-color="{OR}" stop-opacity=".38"/><stop offset="1" stop-color="{OR}" stop-opacity="0"/></radialGradient>',
         '<pattern id="dots" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#F4EDE4" opacity=".08"/></pattern>',
         '<rect width="1600" height="700" rx="22" fill="url(#rg)" class="glow"/><rect width="1600" height="700" rx="22" fill="url(#dots)"/>']
    # funnel body and stage dividers
    poly = f"{cx - top_w / 2},{y0} {cx + top_w / 2},{y0} {cx + bot_w / 2},{y1} {cx - bot_w / 2},{y1}"
    b.append(f'<polygon points="{poly}" fill="#F4EDE4" fill-opacity=".05" stroke="{OR}" stroke-width="2.5" stroke-linejoin="round"/>')
    stages = ["1  LOAD LESS", "2  REDO LESS", "3  CHECK WITH CODE", "4  ROUTE CHEAP", "5  FAN OUT"]
    ys = [y0 + i * (y1 - y0) / 5 for i in range(6)]
    for i, name in enumerate(stages):
        if i:
            hw = half(ys[i])
            b.append(f'<line x1="{cx - hw}" x2="{cx + hw}" y1="{ys[i]}" y2="{ys[i]}" stroke="{OR}" stroke-opacity=".45" stroke-dasharray="6 6"/>')
        b.append(f'<text x="{cx}" y="{ys[i] + 47}" text-anchor="middle" class="m" font-size="{17 if i < 4 else 15}" fill="{CREAM}" fill-opacity=".72" letter-spacing="2">{name}</text>')
    # wasted tokens: fall until the funnel is too narrow for them, then vanish
    for _ in range(54):
        stage = rnd.choice([0, 1, 1, 2, 2, 3, 3, 4])
        end_y = ys[stage + 1] - 4
        y_start = 40 + rnd.random() * 20
        x = cx + rnd.uniform(-1, 1) * (half(end_y) - 14)
        w, h = rnd.choice([16, 20, 26]), 10
        col = rnd.choice([CREAM, CREAM, MUTE, "#b9a99a"])
        b.append(f'<rect class="tk" x="{x:.0f}" y="{y_start:.0f}" width="{w}" height="{h}" rx="3" fill="{col}" '
                 f'style="--d:{end_y - y_start:.0f}px;--t:{rnd.uniform(3.4, 5.2):.1f}s;animation-delay:-{rnd.uniform(0, 5):.1f}s"/>')
    # survivors: the few tokens that change the answer
    for i in range(7):
        b.append(f'<rect class="ok" x="{cx - 9 + rnd.uniform(-22, 22):.0f}" y="{y1 - 20}" width="18" height="10" rx="3" fill="{OR}" style="animation-delay:-{i * 0.45:.2f}s"/>')
    # result card
    b.append(f'<rect x="{cx - 95}" y="{y1 + 62}" width="190" height="96" rx="12" fill="{PANEL}" stroke="{OR}" stroke-width="2.5"/>'
             f'<rect x="{cx - 75}" y="{y1 + 82}" width="110" height="8" rx="4" fill="{OR}"/><rect x="{cx - 75}" y="{y1 + 100}" width="150" height="8" rx="4" fill="{CREAM}" fill-opacity=".5"/>'
             f'<rect x="{cx - 75}" y="{y1 + 118}" width="80" height="8" rx="4" fill="{CREAM}" fill-opacity=".5"/>'
             f'<circle cx="{cx + 66}" cy="{y1 + 136}" r="13" fill="{OR}"/><path d="M{cx + 59} {y1 + 136} l5 6 l10 -12" stroke="{INK}" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    b.append(f'<text x="{cx}" y="{y1 + 190}" text-anchor="middle" class="m" font-size="15" fill="{MUTE}">a small, cheap prompt</text>')
    # left column
    b.append(f'<rect x="70" y="86" width="440" height="34" rx="17" fill="none" stroke="{OR}" stroke-width="1.6"/>'
             f'<text x="290" y="109" text-anchor="middle" class="m" font-size="14" fill="{OR}" letter-spacing="2.4">OPEN SOURCE · MIT · 0 DEPENDENCIES</text>')
    b.append(f'<text x="66" y="236" class="s" font-size="108" font-weight="700" fill="{CREAM}" letter-spacing="-2">cheap</text>'
             f'<text x="66" y="338" class="s" font-size="108" font-weight="700" fill="url(#og)" letter-spacing="-2">inference</text>')
    b.append(f'<text x="72" y="396" class="s" font-size="34" fill="{CREAM}" fill-opacity=".92">Pay for the tokens that change the answer.</text>')
    b.append(f'<text x="72" y="436" class="m" font-size="17" fill="{MUTE}">Load less · Redo less · Check with code · Route cheap · Fan out</text>')
    chips = [("tools", STATS["tools"]), ("workflows", STATS["workflows"]), ("chapters", STATS["chapters"]),
             ("tips", STATS["tips"]), ("prompts", STATS["prompts"]), ("tests", STATS["tests"])]
    x0, y = 72, 478
    for i, (lab, n) in enumerate(chips):
        cxp, cyp = x0 + (i % 3) * 218, y + (i // 3) * 78
        b.append(f'<g class="chip" style="animation-delay:{i * 0.12:.2f}s"><rect x="{cxp}" y="{cyp}" width="200" height="62" rx="14" fill="{PANEL}" stroke="#F4EDE4" stroke-opacity=".12"/>'
                 f'<text x="{cxp + 18}" y="{cyp + 42}" class="s" font-size="38" font-weight="700" fill="{OR}">{n}</text>'
                 f'<text x="{cxp + 18 + 26 * len(str(n))}" y="{cyp + 40}" class="m" font-size="16" fill="{CREAM}" fill-opacity=".8"> {lab}</text></g>')
    b.append(f'<text x="72" y="668" class="m" font-size="15" fill="{MUTE}">v{STATS["version"]}   ·   stdlib-only Python   ·   audited by frontier models</text>')
    return svg(1600, 700, "\n".join(b), "cheap-inference", "Animated tokens fall into a five-stage funnel; only a few come out as a small, cheap prompt.", style)


# ------------------------------------------------------------------ banners
BANNERS = [
    ("short", "THE PROBLEM", "The short version", "Most of the bill is not your question."),
    ("claims", "RECEIPTS", "Bold claims, with receipts", "Every claim ships with the command that checks it."),
    ("quickstart", "60 SECONDS", "Quick start", "Clone it, run it, see the numbers."),
    ("walkthrough", "A WEEK IN FIVE MINUTES", "How it works", "Measure, stop re-reading, check with code."),
    ("levers", "THE METHOD", "The five levers", "Load less. Redo less. Check. Route. Fan out."),
    ("tools", "THE TOOLKIT", "Forty tools, zero dependencies", "Each one does one thing, costs 0 tokens, and explains itself."),
    ("workflows", "ROUTINES", "Ten workflows", "Tools chained into routines you run when a real situation hits."),
    ("review", "AUDITED", "Reviewed by frontier models", "We asked them to break it. Here is what they found."),
    ("compact", "RESEARCHED", "Can cryptic agent language cut the bill?", "Short answer: compact yes, cryptic no. Sources inside."),
    ("guide", "THE FIELD GUIDE", "Eighteen chapters", "From first principles to a signed agent protocol."),
    ("start", "WHERE TO BEGIN", "Pick your starting point", "Ten minutes, one hour, or a whole week."),
    ("social", "ANNOUNCE IT", "Social kit", "Copy, video and icons, ready to reuse."),
    ("learn", "LEARN", "Learning path and glossary", "Read the repo like a course."),
    ("repo", "THE MAP", "What is in this repo", "Everything, in one tree."),
    ("limits", "HONESTY", "Honest limits", "What we do not claim, on purpose."),
    ("faq", "ANSWERS", "FAQ", "The questions people ask first."),
    ("contribute", "JOIN IN", "Contributing and licence", "Falsify a claim, add a tool, send a fix."),
]


def banner(key: str, kicker: str, title: str, sub: str) -> str:
    style = (".bar{transform-origin:left;animation:bar 3s ease-in-out infinite}@keyframes bar{0%{transform:scaleX(.15)}60%,100%{transform:scaleX(1)}}"
             ".fl{animation:fl 5s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-8px)}}")
    n = [b[0] for b in BANNERS].index(key) + 1
    b = [f'<text x="1150" y="112" text-anchor="end" class="s" font-size="120" font-weight="700" fill="{OR}" fill-opacity=".1">{n:02d}</text>',
         f'<rect x="0" y="0" width="10" height="130" rx="5" fill="{OR}"/>',
         f'<text x="44" y="38" class="m" font-size="14" fill="{OR}" letter-spacing="3">{kicker}</text>',
         f'<text x="44" y="84" class="s" font-size="40" font-weight="700" fill="{CREAM}">{title}</text>',
         f'<text x="44" y="112" class="m" font-size="15" fill="{MUTE}">{sub}</text>',
         f'<rect class="bar" x="44" y="122" width="180" height="4" rx="2" fill="url(#og)"/>']
    for i, (x, w) in enumerate([(930, 30), (975, 18), (1010, 24)]):
        b.append(f'<rect class="fl" x="{x}" y="{30 + i * 12}" width="{w}" height="11" rx="3" fill="{OR if i == 1 else CREAM}" fill-opacity=".85" style="animation-delay:-{i * 1.3}s"/>')
    return svg(1200, 130, "\n".join(b), title, sub, style)


# ------------------------------------------------------------------ diagrams
def bill() -> str:
    segs = [("always-loaded guide", 30, MUTE), ("files re-read", 24, "#b9a99a"), ("model used as checker", 16, "#d9c9b8"),
            ("premium model for easy work", 18, CREAM), ("the part that answers you", 12, OR)]
    style = ".g{transform-origin:left;animation:g 4s ease-out infinite}@keyframes g{0%{transform:scaleX(0)}40%,100%{transform:scaleX(1)}}"
    b = [f'<text x="40" y="52" class="s" font-size="28" font-weight="700" fill="{CREAM}">Where a typical bill goes</text>',
         f'<text x="40" y="80" class="m" font-size="14" fill="{MUTE}">illustrative proportions, not a measurement. Measure yours with tools/usage_report.py.</text>']
    x = 40
    for i, (lab, pct, col) in enumerate(segs):
        w = pct / 100 * 1120
        b.append(f'<g class="g" style="animation-delay:{i * .15:.2f}s"><rect x="{x:.0f}" y="110" width="{w - 4:.0f}" height="64" rx="10" fill="{col}"/></g>')
        b.append(f'<text x="{x + 12:.0f}" y="150" class="s" font-size="26" font-weight="700" fill="{INK}">{pct}</text>')
        last = i == len(segs) - 1             # right-align the last label so it cannot run off the card
        b.append(f'<text x="{(x + w - 10) if last else (x + 6):.0f}" y="204" text-anchor="{"end" if last else "start"}" class="m" font-size="13" fill="{OR if last else CREAM}" fill-opacity="{1 if last else .8}">{lab}</text>')
        x += w
    b.append(f'<text x="40" y="244" class="m" font-size="14" fill="{CREAM}" fill-opacity=".85">Cut the first four. Keep the last.</text>')
    return svg(1200, 270, "\n".join(b), "Where a typical bill goes", "A stacked bar of illustrative cost shares; only the last slice answers the question.", style)


def receipts() -> str:
    items = [(("0 tokens", "on checks"), ("python -m unittest", "...NoNetworkTests")), (("1 false quote,", "caught"), ("kb.py lint on", "examples/broken-kb")),
             (("0 dependencies", ""), ("imports in tools/", "are stdlib only")), (("0 cost on", "quiet nights"), ("kb.py status", "prints nothing")),
             (("cryptic is", "not cheaper"), ("codec_cost.py", "on any file")), ((f"{STATS['tests']} tests", ""), ("python -m unittest", "discover -s tests"))]
    style = ".sl{animation:sw 6s ease-in-out infinite;transform-origin:50% 0;transform-box:fill-box}@keyframes sw{50%{transform:rotate(1.2deg)}}"
    b = [f'<text x="40" y="48" class="s" font-size="28" font-weight="700" fill="{CREAM}">Receipts you can run</text>']
    for i, (head, cmd) in enumerate(items):
        x = 36 + i * 188
        b.append(f'<g class="sl" style="animation-delay:-{i}s"><path d="M{x} 74 h166 v196 l-13.8 10 l-13.8 -10 l-13.8 10 l-13.8 -10 l-13.8 10 l-13.8 -10 l-13.8 10 l-13.8 -10 l-13.8 10 l-13.8 -10 l-13.8 10 l-13.8 -10 z" fill="{CREAM}"/>'
                 f'<text x="{x + 14}" y="108" class="s" font-size="18" font-weight="700" fill="{INK}">{head[0]}</text>'
                 f'<text x="{x + 14}" y="131" class="s" font-size="18" font-weight="700" fill="{OR}">{head[1]}</text>'
                 f'<line x1="{x + 14}" x2="{x + 152}" y1="150" y2="150" stroke="{INK}" stroke-opacity=".3" stroke-dasharray="4 4"/>'
                 f'<text x="{x + 14}" y="180" class="m" font-size="11" fill="{INK}">$ {cmd[0]}</text><text x="{x + 14}" y="198" class="m" font-size="11" fill="{INK}">  {cmd[1]}</text>'
                 f'<text x="{x + 14}" y="244" class="m" font-size="11" fill="{OR}" font-weight="700">RECEIPT OK</text></g>')
    return svg(1200, 300, "\n".join(b), "Receipts", "Six receipt slips, each pairing a claim with the command that checks it.", style)


def terminal() -> str:
    lines = [("$ python tools/prompt_lint.py examples/bad-prompt.md", CREAM), ("prompt_lint: 6 finding(s) in 1 file(s)", OR),
             ("$ python tools/compress_roi.py --saved-input 300 --output-delta 40 \\", CREAM), ("      --in-price 1 --out-price 5", CREAM),
             ("net per request: 0.000100 (saves)   break-even: output may grow by at most 60 tokens", OR),
             ("$ python -m unittest discover -s tests", CREAM), (f"Ran {STATS['tests']} tests   OK", OR)]
    style = ".ln{opacity:1;animation:show 12s steps(1) infinite}@keyframes show{0%{opacity:0}var(--p){opacity:1}100%{opacity:1}}.cur{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
    b = [f'<rect x="30" y="24" width="1140" height="292" rx="14" fill="#120e0b" stroke="#F4EDE4" stroke-opacity=".15"/>',
         f'<circle cx="60" cy="48" r="7" fill="#ff5f56"/><circle cx="84" cy="48" r="7" fill="#ffbd2e"/><circle cx="108" cy="48" r="7" fill="#27c93f"/>',
         f'<text x="600" y="53" text-anchor="middle" class="m" font-size="13" fill="{MUTE}">cheap-inference</text>']
    for i, (t, col) in enumerate(lines):
        p = f"{4 + i * 11}%"
        b.append(f'<text class="ln m" x="56" y="{92 + i * 30}" font-size="16" fill="{col}" style="--p:{p}">{t}</text>')
    b.append(f'<rect class="cur" x="56" y="{92 + len(lines) * 30 - 14}" width="10" height="18" fill="{OR}"/>')
    return svg(1200, 340, "\n".join(b), "Terminal", "Three commands: a prompt lint, a net-cost check and the test suite.", style)


TAGLINES = {"MEASURE": "see where tokens and money go", "SHRINK": "send fewer tokens for the same job", "SKIP": "do not pay twice for the same work",
            "ROUTE AND GATE": "cheapest model that passes a check", "CACHE AND SESSIONS": "reuse prefixes, restart at the right time",
            "KNOWLEDGE AND AGENTS": "a checked wiki and readable agents"}
GROUPS = [
    ("MEASURE", ["tokens", "token_calibrate", "usage_report", "output_audit", "waste_finder", "budget", "schema_diet", "costcalc", "wiki_roi", "compress_roi", "codec_cost"]),
    ("SHRINK", ["prompt_lint", "compact", "chunker", "payload_compact", "fewshot_prune", "history_trim", "telegraph", "codebook", "topk"]),
    ("SKIP", ["dedup", "prefilter", "response_cache", "singleflight", "batch_pack", "repair_plan", "edit_guard"]),
    ("ROUTE AND GATE", ["router", "ladder_log", "cascade", "lane_picker", "eval_gate", "preflight"]),
    ("CACHE AND SESSIONS", ["cache_sim", "cache_breakeven", "wave_plan", "session_budget"]),
    ("KNOWLEDGE AND AGENTS", ["kb", "opacity_audit", "agent_msg"]),
]
V21 = {"schema_diet", "payload_compact", "fewshot_prune", "history_trim", "token_calibrate", "prefilter", "cascade", "topk", "batch_pack", "repair_plan", "response_cache",
       "singleflight", "cache_breakeven", "wave_plan", "output_audit", "waste_finder", "preflight", "wiki_roi", "edit_guard", "eval_gate", "lane_picker"}
V22 = {"telegraph", "codebook", "compress_roi", "codec_cost", "opacity_audit", "agent_msg"}


def toolmap() -> str:
    assert sum(len(g[1]) for g in GROUPS) == STATS["tools"], "tool map and STATS disagree"
    style = ".c{animation:in .8s ease-out both}@keyframes in{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}"
    b = []
    for gi, (name, tools) in enumerate(GROUPS):
        x, y = 30 + (gi % 3) * 385, 24 + (gi // 3) * 270
        b.append(f'<g class="c" style="animation-delay:{gi * .12:.2f}s"><rect x="{x}" y="{y}" width="365" height="250" rx="14" fill="{PANEL}" stroke="#F4EDE4" stroke-opacity=".12"/>'
                 f'<text x="{x + 20}" y="{y + 34}" class="m" font-size="14" fill="{OR}" letter-spacing="2.4">{name}</text>'
                 f'<text x="{x + 345}" y="{y + 36}" text-anchor="end" class="s" font-size="26" font-weight="700" fill="{CREAM}" fill-opacity=".25">{len(tools)}</text>')
        for i, t in enumerate(tools):
            col = GOLD if t in V22 else (OR if t in V21 else CREAM)
            tx, ty = x + 22 + (i % 2) * 170, y + 66 + (i // 2) * 30
            b.append(f'<circle cx="{tx}" cy="{ty - 5}" r="4.5" fill="{col}"/><text x="{tx + 14}" y="{ty}" class="m" font-size="14" fill="{CREAM}" fill-opacity=".9">{t}</text>')
        b.append(f'<text x="{x + 20}" y="{y + 234}" class="m" font-size="12.5" fill="{MUTE}">{TAGLINES[name]}</text></g>')
    b.append(f'<g class="m" font-size="13" fill="{CREAM}" fill-opacity=".8"><circle cx="40" cy="578" r="5" fill="{CREAM}"/><text x="54" y="583">foundation (2.0)</text>'
             f'<circle cx="220" cy="578" r="5" fill="{OR}"/><text x="234" y="583">added in 2.1</text><circle cx="360" cy="578" r="5" fill="{GOLD}"/><text x="374" y="583">added in 2.2</text></g>')
    return svg(1200, 604, "\n".join(b), "Tool map", "The forty tools grouped by job: measure, shrink, skip, route and gate, cache and sessions, knowledge and agents.", style)


FLOWS = [("weekly_audit", "usage > output > waste > budget > lint"), ("safe_downgrade", "eval gate > cascade > cost"), ("bulk_job_planner", "prefilter > pack > cost"),
         ("session_hygiene", "trim > restart maths"), ("context_diet", "tokens > schemas > lint > budget"), ("long_doc_qa", "chunk > BM25 > estimate"),
         ("repair_failed_fields", "validate > plan > merge"), ("cache_decision", "tokens > break-even > waves"),
         ("compression_decision", "encodings > clip > alias > net"), ("agent_protocol_audit", "verify > replay > opacity")]


def workflows() -> str:
    style = ".pl{animation:pl 3s ease-in-out infinite}@keyframes pl{50%{opacity:.25}}"
    b = []
    for i, (n, chain) in enumerate(FLOWS):
        x, y = 24 + (i % 5) * 235, 24 + (i // 5) * 220
        b.append(f'<rect x="{x}" y="{y}" width="222" height="200" rx="14" fill="{PANEL}" stroke="#F4EDE4" stroke-opacity=".12"/>'
                 f'<text x="{x + 16}" y="{y + 34}" class="m" font-size="12" fill="{OR}" letter-spacing="1.6">WORKFLOW {i + 1:02d}</text>'
                 f'<text x="{x + 16}" y="{y + 66}" class="s" font-size="{19 if len(n) < 17 else 16}" font-weight="700" fill="{CREAM}">{n}</text>')
        for j, step in enumerate(chain.split(" > ")):
            b.append(f'<circle class="pl" cx="{x + 24}" cy="{y + 96 + j * 20}" r="4" fill="{OR}" style="animation-delay:-{j * .5}s"/>'
                     f'<text x="{x + 38}" y="{y + 100 + j * 20}" class="m" font-size="12.5" fill="{CREAM}" fill-opacity=".82">{step}</text>')
    return svg(1200, 448, "\n".join(b), "Workflows", "Ten workflow cards, each showing the tools it chains.", style)


def review() -> str:
    style = ".ar{stroke-dasharray:8 8;animation:da 1.2s linear infinite}@keyframes da{to{stroke-dashoffset:-16}}.pu{animation:pu 3s ease-in-out infinite}@keyframes pu{50%{transform:scale(1.05)}}"
    b = [f'<text x="40" y="46" class="s" font-size="26" font-weight="700" fill="{CREAM}">We asked frontier models to break it</text>']
    names = ["Claude Fable 5.2", "Gemini 4 Neon", "GPT 6.2 Astra", "Grok 4.7"]
    for i, n in enumerate(names):
        y = 76 + i * 62
        b.append(f'<rect x="40" y="{y}" width="230" height="46" rx="12" fill="{PANEL}" stroke="#F4EDE4" stroke-opacity=".2"/><text x="60" y="{y + 29}" class="m" font-size="15" fill="{CREAM}">{n}</text>'
                 f'<path class="ar" d="M270 {y + 23} C 360 {y + 23}, 380 190, 470 190" stroke="{OR}" stroke-width="2.4" fill="none"/>')
    b.append(f'<g class="pu" style="transform-origin:560px 190px"><rect x="470" y="140" width="180" height="100" rx="16" fill="{OR}"/>'
             f'<text x="560" y="180" text-anchor="middle" class="s" font-size="22" font-weight="700" fill="{INK}">verify each</text><text x="560" y="210" text-anchor="middle" class="s" font-size="22" font-weight="700" fill="{INK}">finding</text></g>')
    outs = [("2.1.0 audit", "4 models: 61 findings,", "39 technique ideas"), ("2.2.1 audit", "3 models re-read the", "2.2.0 additions")]
    for i, (h, l1, l2) in enumerate(outs):
        y = 100 + i * 118
        b.append(f'<path class="ar" d="M650 190 C 720 190, 730 {y + 40}, 800 {y + 40}" stroke="{GOLD}" stroke-width="2.4" fill="none"/>'
                 f'<rect x="800" y="{y}" width="340" height="84" rx="14" fill="{PANEL}" stroke="{GOLD}" stroke-opacity=".7"/>'
                 f'<text x="822" y="{y + 30}" class="m" font-size="13" fill="{GOLD}" letter-spacing="2">{h.upper()}</text>'
                 f'<text x="822" y="{y + 52}" class="m" font-size="15" fill="{CREAM}">{l1}</text><text x="822" y="{y + 72}" class="m" font-size="15" fill="{CREAM}">{l2}</text>')
    b.append(f'<text x="40" y="340" class="m" font-size="13" fill="{MUTE}">Accepted, partly accepted and declined findings are listed in docs/15-multi-model-review.md. Raw answers: docs/reviews/.</text>')
    return svg(1200, 366, "\n".join(b), "Multi-model review", "Four then three frontier models feed a verification step that produces fixes.", style)


def compact_bars() -> str:
    import codec_cost
    src = (ROOT / "docs" / "01-why-context-costs.md").read_text(encoding="utf-8")
    rows = {r["encoding"]: r["vs_plain"] for r in codec_cost.table(src)}
    order = ["plain", "telegraphic", "gzip+base64", "percent", "base64", "hex"]
    style = ".bb{transform-origin:left;animation:g 4s ease-out infinite}@keyframes g{0%{transform:scaleX(0)}45%,100%{transform:scaleX(1)}}"
    b = [f'<text x="40" y="46" class="s" font-size="26" font-weight="700" fill="{CREAM}">Cryptic is not cheaper</text>',
         f'<text x="40" y="72" class="m" font-size="13" fill="{MUTE}">estimated tokens relative to plain text, for docs/01-why-context-costs.md. Ratios are stated planning assumptions.</text>']
    unit = 190
    for i, k in enumerate(order):
        v = rows[k]
        y = 100 + i * 42
        col = OR if v > 1.1 else (CREAM if k == "plain" else GOLD)
        b.append(f'<text x="40" y="{y + 22}" class="m" font-size="15" fill="{CREAM}">{k}</text>'
                 f'<g class="bb" style="animation-delay:{i * .12:.2f}s"><rect x="210" y="{y}" width="{max(6, v * unit):.0f}" height="28" rx="7" fill="{col}"/></g>'
                 f'<text x="{216 + v * unit:.0f}" y="{y + 21}" class="m" font-size="15" fill="{CREAM}">{v:.2f}x</text>')
    b.append(f'<line x1="{210 + unit}" x2="{210 + unit}" y1="92" y2="354" stroke="{CREAM}" stroke-opacity=".4" stroke-dasharray="4 5"/><text x="{210 + unit + 6}" y="372" class="m" font-size="12" fill="{MUTE}">1.00x = plain text</text>')
    return svg(1200, 392, "\n".join(b), "Encoding cost", "Bars compare estimated token cost of encodings against plain text; base64 and hex cost several times more.", style)


CH = ["Why", "Tiers", "KB", "Checks", "Ingest", "Ladder", "Fan-out", "Cache", "Failure", "Checklist", "Prompts", "Tips", "Recipes", "Receipts", "Review", "Advanced", "Workflows", "Compact"]


def shelf() -> str:
    style = ".sp{transform-origin:50% 100%;animation:up 3s ease-out infinite}@keyframes up{0%{transform:scaleY(.2)}40%,100%{transform:scaleY(1)}}"
    b = []
    for i, name in enumerate(CH):
        h = 190 + (i * 37 % 5) * 12
        x = 30 + i * 64
        col = [OR, CREAM, GOLD, "#b9a99a"][i % 4]
        b.append(f'<g class="sp" style="animation-delay:{i * .06:.2f}s"><rect x="{x}" y="{270 - h}" width="56" height="{h}" rx="6" fill="{col}"/>'
                 f'<text x="{x + 28}" y="{270 - h + 26}" text-anchor="middle" class="s" font-size="20" font-weight="700" fill="{INK}">{i + 1}</text>'
                 f'<text transform="translate({x + 34},{270 - h + 46}) rotate(90)" class="m" font-size="14" fill="{INK}" font-weight="700">{name}</text></g>')
    b.append(f'<rect x="20" y="270" width="1160" height="10" rx="5" fill="{MUTE}"/>')
    return svg(1200, 300, "\n".join(b), "Field guide", "Eighteen book spines, one per chapter.", style)


def levers() -> str:
    items = [("1", "LOAD LESS", "tiers, hot cache"), ("2", "REDO LESS", "hash, manifest"), ("3", "CHECK WITH CODE", "lint, quotes"), ("4", "ROUTE CHEAP", "ladder, gate"), ("5", "FAN OUT", "short summaries")]
    style = ".dot{animation:mv 6s linear infinite}@keyframes mv{0%{transform:translateX(0)}100%{transform:translateX(960px)}}.nd{animation:nd 6s ease-in-out infinite}@keyframes nd{50%{transform:scale(1.08)}}"
    b = [f'<line x1="120" x2="1080" y1="100" y2="100" stroke="{OR}" stroke-width="3" stroke-dasharray="3 9" stroke-linecap="round"/>',
         f'<circle class="dot" cx="120" cy="100" r="7" fill="{GOLD}"/>']
    for i, (n, t, s) in enumerate(items):
        x = 120 + i * 240
        b.append(f'<g class="nd" style="transform-origin:{x}px 100px;animation-delay:{i * 1.2}s"><circle cx="{x}" cy="100" r="42" fill="{PANEL}" stroke="{OR}" stroke-width="3"/>'
                 f'<text x="{x}" y="114" text-anchor="middle" class="s" font-size="40" font-weight="700" fill="{OR}">{n}</text></g>'
                 f'<text x="{x}" y="172" text-anchor="middle" class="m" font-size="15" fill="{CREAM}" letter-spacing="1.5">{t}</text>'
                 f'<text x="{x}" y="194" text-anchor="middle" class="m" font-size="13" fill="{MUTE}">{s}</text>')
    return svg(1200, 220, "\n".join(b), "Five levers", "Five numbered nodes connected by a line with a moving dot.", style)


def main() -> int:
    out = HERE
    write(out / "hero.svg", hero())
    for key, k, t, s in BANNERS:
        write(out / "banners" / f"{key}.svg", banner(key, k, t, s))
    for name, fn in [("bill", bill), ("receipts", receipts), ("terminal", terminal), ("toolmap", toolmap), ("workflows", workflows),
                     ("review", review), ("compact-bars", compact_bars), ("shelf", shelf), ("levers", levers)]:
        write(out / f"{name}.svg", fn())
    print(f"wrote hero, {len(BANNERS)} banners and 9 diagrams to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
