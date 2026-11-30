<div align="center">

<img src="docs/images/hero.svg" width="100%" alt="cheap-inference: wasted tokens fall into a five-stage funnel and only a small, cheap prompt comes out">

<br>

# cheap-inference <sub>2.2.1</sub>

### Pay for the tokens that change the answer.

A tested, zero-dependency Python toolkit (40 tools, 10 workflows) and an 18-chapter field guide for cutting what you spend on language models, audited by frontier models. Load less. Redo less. Check with code. Route cheap first. Fan out with summaries.

<br>

<a href="https://github.com/paulfxyz/cheap-inference/actions/workflows/ci.yml"><img src="docs/images/badges/tests.svg" alt="151 tests, run in CI"></a>
<a href="LICENSE"><img src="docs/images/badges/licence.svg" alt="Licence: MIT"></a>
<img src="docs/images/badges/version.svg" alt="Version 2.2.1">
<img src="docs/images/badges/python.svg" alt="Python 3.10+">
<img src="docs/images/badges/dependencies.svg" alt="Dependencies: 0">
<img src="docs/images/badges/tokens.svg" alt="Tokens spent on checks: 0">
<br>
<img src="docs/images/badges/tools.svg" alt="40 tools">
<img src="docs/images/badges/workflows.svg" alt="10 workflows">
<img src="docs/images/badges/chapters.svg" alt="18 chapters">
<img src="docs/images/badges/prompts.svg" alt="62 prompts">
<img src="docs/images/badges/tips.svg" alt="174 tips">
<img src="docs/images/badges/audited.svg" alt="Audited by frontier models">
<br>
<a href="https://github.com/paulfxyz/cheap-inference/releases/tag/v2.2.1"><img src="docs/images/badges/release.svg" alt="Release v2.2.1"></a>
<a href="https://github.com/paulfxyz/cheap-inference/stargazers"><img src="docs/images/badges/star.svg" alt="Star on GitHub"></a>

<br><br>

<img src="docs/images/levers.svg" width="86%" alt="Five levers: load less, redo less, check with code, route cheap, fan out">

</div>

<br>

<div align="center">

## Table of contents

</div>

| | Section | What you get |
| :-: | --- | --- |
| 01 | [The short version](#the-short-version) | Why most of the bill is not your question |
| 02 | [Bold claims, with receipts](#bold-claims-with-receipts) | Nine claims, each with the command that checks it |
| 03 | [Quick start](#quick-start) | Eight commands, sixty seconds |
| 04 | [How it works](#how-it-works-a-five-minute-walkthrough) | One imaginary week, measured |
| 05 | [The five levers](#the-five-levers) | The method: load less, redo less, check, route, fan out |
| 06 | [The tools](#the-tools) | Forty tools in six jobs, plus a symptom-to-tool finder |
| 07 | [Workflows](#workflows) | Ten routines and two GitHub Actions |
| 08 | [Reviewed by frontier models](#reviewed-by-frontier-models) | What the audits found and what we changed |
| 09 | [Can cryptic agent language cut the bill?](#can-cryptic-agent-language-cut-the-bill) | The researched answer, with sources |
| 10 | [The field guide](#the-field-guide) | Eighteen chapters, 62 prompts, 174 tips |
| 11 | [Pick your starting point](#pick-your-starting-point) | Ten minutes, one hour, one week |
| 12 | [Social kit](#social-kit) | Copy, video and icons to announce your own work |
| 13 | [Learning path](#learning-path) | Read the repo like a course, with a glossary |
| 14 | [What is in this repo](#what-is-in-this-repo) | The tree |
| 15 | [Honest limits](#honest-limits) | What we do not claim |
| 16 | [FAQ](#faq) | The questions people ask first |
| 17 | [Contributing](#contributing) | Falsify a claim, add a tool |

<br>

<h2 align="center"><a id="the-short-version"></a><img src="docs/images/banners/short.svg" width="100%" alt="The short version"></h2>

Most of what you pay a model for is not your question. It is the guide loaded in every session, the knowledge base opened for a question that never needed it, the 500 files re-read because nothing remembered they were done, the review pass a script could have done for free, and the premium model used to rename a file.

This repository attacks that waste with habits, templates and small Python tools. **None of the checks needs a model to run.** Every tool is a single, heavily commented file you can read in ten minutes.

<div align="center">
<img src="docs/images/bill.svg" width="94%" alt="A stacked bar of illustrative cost shares: four slices are overhead and one slice answers your question">
</div>

> **One line to remember:** *if code can do it, never pay a model to do it.*

<h2 align="center"><a id="bold-claims-with-receipts"></a><img src="docs/images/banners/claims.svg" width="100%" alt="Bold claims, with receipts"></h2>

Every claim has a command that checks it. Run them. If one fails for you, open an issue. Full list in [chapter 14](docs/14-claims-and-receipts.md).

<div align="center">
<img src="docs/images/receipts.svg" width="100%" alt="Six receipt slips, each pairing a claim with the command that checks it">
</div>

<table>
<tr>
<td width="33%" valign="top">

### 0 tokens
The 40 tools never call a model or the network, so every check is free. Repairing what a check finds still costs what it costs.

<sub>Receipt: `python -m unittest tests.test_tools.NoNetworkTests` fails on any network import.</sub>

</td>
<td width="33%" valign="top">

### 1 false quote, caught
A model reviewer can read straight past a planted lie. A 10-rule script checks every quoted word against its source in milliseconds.

<sub>Receipt: `kb.py --root examples/broken-kb lint`</sub>

</td>
<td width="33%" valign="top">

### 0 cost on quiet nights
Hash every source. When nothing changed, the nightly job exits before any model call.

<sub>Receipt: `kb.py status` prints nothing.</sub>

</td>
</tr>
<tr>
<td valign="top">

### 1 line, whole cache
One timestamp at the top of a prompt can zero your cache hit rate. Order is the discount.

<sub>Receipt: `python tools/cache_sim.py`</sub>

</td>
<td valign="top">

### Monthly, not once
Always-loaded files are billed on every session. The budget checker prints the monthly loading bill.

<sub>Receipt: `python tools/budget.py examples/budget.json`</sub>

</td>
<td valign="top">

### 0 dependencies
Python standard library only. Clone, run, read. Nothing to install, nothing to trust.

<sub>Receipt: imports in `tools/`.</sub>

</td>
</tr>
<tr>
<td valign="top">

### Cryptic is not cheaper
Base64, hex and percent-escapes cost several times more tokens than plain text. Compact and readable wins.

<sub>Receipt: `python tools/codec_cost.py docs/01-why-context-costs.md`</sub>

</td>
<td valign="top">

### Net, not gross
Trimming 300 input tokens can lose money if the answer grows by 100. The tool prints the break-even.

<sub>Receipt: `python tools/compress_roi.py --saved-input 300 --output-delta 40 --in-price 1 --out-price 5`</sub>

</td>
<td valign="top">

### Audited, then fixed
Two rounds of frontier-model review found real bugs. Findings, fixes and declined items are public.

<sub>Receipt: [`docs/reviews/`](docs/reviews/) and chapter 15.</sub>

</td>
</tr>
</table>

<div align="center">
<img src="docs/images/lint-animated.svg" width="88%" alt="Animated: a linter sweeps a page and flags a quote that is not in the source, spending zero tokens">
</div>

<h2 align="center"><a id="quick-start"></a><img src="docs/images/banners/quickstart.svg" width="100%" alt="Quick start"></h2>

<div align="center">
<img src="docs/images/terminal.svg" width="94%" alt="A terminal running a prompt lint, a net-cost check and the test suite">
</div>

```bash
git clone https://github.com/paulfxyz/cheap-inference.git
cd cheap-inference

python tools/tokens.py templates/AGENTS.md templates/hot.md        # what does my context weigh?
python tools/budget.py examples/budget.json                        # does it fit, and what is the monthly bill?
python tools/prompt_lint.py templates/AGENTS.md                    # filler, volatile lines, eager imports
python tools/kb.py --root examples/broken-kb lint                  # a lie, caught for free
python tools/router.py "deep research on every competitor"         # which rung of the ladder?
python tools/cache_sim.py                                          # why prompt order is a discount
python tools/session_budget.py --turns 60 --per-turn 700           # when to start a fresh session
python -m unittest discover -s tests -v                            # 151 tests
```

<details>
<summary><strong>What the linter prints on the broken example</strong></summary>

```
wiki/lonely.md: frontmatter lacks 'updated'
wiki/lonely.md: source raw/gone.md does not exist
wiki/lonely.md: unresolved TODO/FIXME
wiki/memex.md: broken link [[nonexistent-page]]
wiki/memex.md: QUOTE NOT IN SOURCE -> "The memex was first built in 1975" (raw/memex.md)
wiki/lonely.md: orphan (no inbound links)
wiki/memex.md: orphan (no inbound links)
lint: 7 problem(s) in 2 pages
```

</details>

<h2 align="center"><a id="how-it-works-a-five-minute-walkthrough"></a><img src="docs/images/banners/walkthrough.svg" width="100%" alt="How it works: a five-minute walkthrough"></h2>

Follow one imaginary week to see how the pieces fit. Every number below comes from a tool you can run.

**Monday: measure.** Your project guide is 223 tokens and your hot cache is 32. `budget.py` multiplies that by 300 sessions a month and prints `~76,500 tokens/month` of pure loading. Nothing is wrong yet; you now have a baseline.

**Tuesday: trim.** `prompt_lint.py` flags a date at the top of the guide (it breaks caching), five filler phrases, a repeated rule and an eager `@wiki/index.md` import. You fix all four. The guide shrinks and the first lines become stable, so a provider that supports prompt caching can reuse them.

**Wednesday: stop re-reading.** You point `kb.py` at your notes. `kb.py status` lists only the two files that changed since the last ingest. The model reads those two, writes pages with quote lines, and `kb.py lint` checks every quote word for word. One planted false quote is caught in milliseconds, for 0 tokens.

**Thursday: route.** A bulk job arrives: 400 strings to translate. `router.py --items 400` says rung 4, fan-out. `costcalc.py` (with your own prices) shows the spread between a small model, a batch route and a premium model. You pick the cheap one and add a validator.

**Friday: look at the bill.** You export usage and run `usage_report.py`. One task is 72% of all tokens with a 0% cache rate. That is next week's work: reorder its prompt stable-first.

The loop is always the same: **measure, trim, check, route, review.** The tools are small on purpose so you can read each one and adapt it.

<h2 align="center"><a id="the-five-levers"></a><img src="docs/images/banners/levers.svg" width="100%" alt="The five levers"></h2>

```mermaid
flowchart LR
    A[Task] --> B{Needs the<br/>knowledge base?}
    B -- no --> C[Answer inline]
    B -- yes --> D[hot.md] --> E{Enough?}
    E -- yes --> Z[Done]
    E -- no --> F[index.md] --> G[sub-index] --> H[pages]
    H --> Z
    C --> Z
```

| | Lever | In one sentence | Chapter | Tool |
| :-: | --- | --- | :-: | --- |
| 1 | **Load less** | Read a hot cache, then an index, then pages. Stop at the first tier that answers. | [2](docs/02-tiered-loading.md) | `budget.py` `tokens.py` |
| 2 | **Redo less** | Hash sources; process only NEW, CHANGED, DELETED. | [5](docs/05-incremental-ingest.md) | `kb.py status` |
| 3 | **Check with code** | Quotes, links, orphans, staleness: all verified by script. | [4](docs/04-deterministic-checks.md) | `kb.py lint` `dedup.py` |
| 4 | **Route cheap first** | Lowest rung that can do it; climb with a reason. | [6](docs/06-routing-ladder.md) | `router.py` `ladder_log.py` |
| 5 | **Fan out with summaries** | One cheap worker per source, three lines back, one fresh verifier. | [7](docs/07-fan-out.md) | prompts P21 to P24 |

<div align="center">
<img src="docs/images/tiers.svg" width="80%" alt="Tiered loading: hot cache, index, sub-index, pages">
</div>

### 1. Load less

Add one sentence to every guide: *do not open the knowledge base for general questions.* Keep a hot cache under a dozen lines. Never import big files eagerly: an import costs as much as pasting the file in.

<div align="center">
<img src="docs/images/savings-animated.svg" width="80%" alt="Animated bars: a bloated always-loaded guide shrinks after a diet">
</div>

### 2. Redo less

The manifest records which source became which pages, at which hash. Cost follows what changed, not how big the vault is.

<div align="center">
<img src="docs/images/flow.svg" width="85%" alt="Incremental ingest loop with deterministic status and lint steps">
</div>

### 3. Check with code

A model reviewing its own work tends to agree with itself. A script cannot be talked out of a rule. Ten rules, zero tokens, exit code 2 that a hook can feed straight back to the model.

### 4. Route cheap first

<div align="center">
<img src="docs/images/ladder-animated.svg" width="80%" alt="Animated marker climbing the six-rung cheap-first ladder, one rung at a time">
</div>

Rung 0 is an inline answer. Rung 5 is a premium model. The rule: **climb one rung at a time, and only when you can say what failed.** Explicit instructions always win.

### 5. Fan out with summaries

Forty documents in the main thread are paid for on every later turn. Forty workers returning three lines each are not.

<h2 align="center"><a id="the-tools"></a><img src="docs/images/banners/tools.svg" width="100%" alt="The tools"></h2>

Forty single-file tools in [`tools/`](tools/). Standard library only. Every function documented. Every tool has tests. The first 13 are the foundation; the 21 marked new in 2.1.0 come from a [four-model review](docs/15-multi-model-review.md) ([chapter 16](docs/16-advanced-techniques.md)); the 6 marked 2.2.0 come from the [compact-notation research](docs/18-compact-notation.md).

<div align="center">
<img src="docs/images/toolmap.svg" width="100%" alt="The forty tools grouped by job: measure, shrink, skip, route and gate, cache and sessions, knowledge and agents">
</div>

| Tool | What it does for you | Tokens |
| --- | --- | :-: |
| [`kb.py`](tools/kb.py) | Incremental `status`, `done`, 10-rule `lint`, `index`, `stats`, `stale` for a model-written wiki | 0 |
| [`prompt_lint.py`](tools/prompt_lint.py) | Finds filler, volatile text at the top, eager imports, repeats, missing output limits | 0 |
| [`budget.py`](tools/budget.py) | Per-file and total budgets for always-loaded text, plus the monthly loading bill | 0 |
| [`tokens.py`](tools/tokens.py) | Token estimates for files and folders, optional exact count | 0 |
| [`usage_report.py`](tools/usage_report.py) | Ranks where tokens go from a usage log and gives one actionable hint | 0 |
| [`costcalc.py`](tools/costcalc.py) | Compares a workload across routes with cached-input and batch multipliers (your prices) | 0 |
| [`router.py`](tools/router.py) | Transparent, editable cheap-first router | 0 |
| [`ladder_log.py`](tools/ladder_log.py) | Learns the lowest rung that worked for each task kind and makes it the floor | 0 |
| [`cache_sim.py`](tools/cache_sim.py) | Shows how prompt order changes the cacheable share | 0 |
| [`session_budget.py`](tools/session_budget.py) | Models when splitting a long session beats continuing it | 0 |
| [`compact.py`](tools/compact.py) | Shrinks logs and tool output before they enter a context | 0 |
| [`chunker.py`](tools/chunker.py) | Splits giant Markdown into small linked pages ready for the wiki | 0 |
| [`dedup.py`](tools/dedup.py) | Near-duplicate page finder with shingles and Jaccard similarity | 0 |
| [`schema_diet.py`](tools/schema_diet.py) | **New.** Weighs tool and function schemas sent on every request; flags tools never called | 0 |
| [`payload_compact.py`](tools/payload_compact.py) | **New.** Compares JSON against delimited rows for a list of records | 0 |
| [`fewshot_prune.py`](tools/fewshot_prune.py) | **New.** Keeps the fewest few-shot examples with the same coverage | 0 |
| [`history_trim.py`](tools/history_trim.py) | **New.** Stubs stale tool outputs in a chat history and writes a checkpoint | 0 |
| [`token_calibrate.py`](tools/token_calibrate.py) | **New.** Measures chars per token by content kind on your own data | 0 |
| [`prefilter.py`](tools/prefilter.py) | **New.** Collapses duplicates and applies free rules before a bulk job | 0 |
| [`cascade.py`](tools/cascade.py) | **New.** Break-even acceptance rate for cheap-first with a validator | 0 |
| [`topk.py`](tools/topk.py) | **New.** BM25 passage selection under a token budget | 0 |
| [`batch_pack.py`](tools/batch_pack.py) | **New.** Micro-batches with IDs and a partial-retry plan | 0 |
| [`repair_plan.py`](tools/repair_plan.py) | **New.** Re-asks only the invalid fields, then merges | 0 |
| [`response_cache.py`](tools/response_cache.py) | **New.** Exact-match answer cache with TTL and atomic writes | 0 |
| [`singleflight.py`](tools/singleflight.py) | **New.** Identical in-flight requests share one call; debounce helper | 0 |
| [`cache_breakeven.py`](tools/cache_breakeven.py) | **New.** Reuses needed before caching pays, given write premium and minimum prefix | 0 |
| [`wave_plan.py`](tools/wave_plan.py) | **New.** One warm-up request, then waves inside the cache lifetime | 0 |
| [`output_audit.py`](tools/output_audit.py) | **New.** Ranks output and reasoning tokens; flags requests that hit the cap | 0 |
| [`waste_finder.py`](tools/waste_finder.py) | **New.** Finds retries, loops and repeated requests in a log | 0 |
| [`preflight.py`](tools/preflight.py) | **New.** Catches doomed requests before they are billed | 0 |
| [`wiki_roi.py`](tools/wiki_roi.py) | **New.** Break-even for building a wiki from your own numbers | 0 |
| [`edit_guard.py`](tools/edit_guard.py) | **New.** Applies SEARCH/REPLACE patches all-or-nothing | 0 |
| [`eval_gate.py`](tools/eval_gate.py) | **New.** Quality gate with Wilson confidence intervals for any cost change | 0 |
| [`lane_picker.py`](tools/lane_picker.py) | **New.** Cheapest service lane that meets a deadline | 0 |
| [`telegraph.py`](tools/telegraph.py) | **New in 2.2.0.** Clipped prose that never touches code, quotes, numbers or negations | 0 |
| [`codebook.py`](tools/codebook.py) | **New in 2.2.0.** Lossless aliases for repeated long strings, net of the legend cost | 0 |
| [`compress_roi.py`](tools/compress_roi.py) | **New in 2.2.0.** Net money of input or output compression, with the break-even output growth | 0 |
| [`codec_cost.py`](tools/codec_cost.py) | **New in 2.2.0.** Shows base64, hex and percent encodings cost MORE tokens than plain text | 0 |
| [`opacity_audit.py`](tools/opacity_audit.py) | **New in 2.2.0.** Flags encoded blobs, hidden characters and identifier soup in logs | 0 |
| [`agent_msg.py`](tools/agent_msg.py) | **New in 2.2.0.** Fixed verbs, signed one-line messages between agents, readable by humans | 0 |

<br>

### Symptom to tool

| If your problem is... | Start with | Then |
| --- | --- | --- |
| "I do not know where the money goes" | `usage_report.py`, `output_audit.py` | `waste_finder.py`, workflow `weekly_audit` |
| "Every request is heavy before I type anything" | `budget.py`, `schema_diet.py` | workflow `context_diet` |
| "My long sessions get expensive" | `session_budget.py`, `history_trim.py` | workflow `session_hygiene` |
| "I process thousands of similar items" | `prefilter.py`, `batch_pack.py` | `repair_plan.py`, workflow `bulk_job_planner` |
| "A cheaper model might be good enough" | `eval_gate.py`, `cascade.py` | workflow `safe_downgrade` |
| "Caching never seems to hit" | `cache_sim.py`, `cache_breakeven.py` | `wave_plan.py`, workflow `cache_decision` |
| "I only need a passage from a long document" | `chunker.py`, `topk.py` | workflow `long_doc_qa` |
| "Model edits rewrite whole files" | `edit_guard.py` | prompt P43 |
| "Should I compress this prompt?" | `compress_roi.py`, `codec_cost.py` | workflow `compression_decision` |
| "My agents talk to each other" | `agent_msg.py`, `opacity_audit.py` | workflow `agent_protocol_audit` |
| "Is a wiki worth building for us?" | `wiki_roi.py` | `kb.py`, chapters 3 and 5 |

<details>
<summary><strong>Tool-by-tool, with real output</strong></summary>

<br>

**`tokens.py`** estimates what a file costs to load.

```
$ python tools/tokens.py templates/AGENTS.md
file                      chars   ~tok(c/4)  ~tok(w*1.33)
templates/AGENTS.md         892         223           195
```

**`budget.py`** turns that into a monthly bill and fails (exit 2) when a file is over its limit.

```
$ python tools/budget.py examples/budget.json
ok       templates/AGENTS.md          223 / 700
ok       TOTAL                        255 / 1500
Loading cost: ~76,500 tokens/month over 300 sessions
```

**`prompt_lint.py`** finds wasteful patterns without calling a model.

```
$ python tools/prompt_lint.py examples/bad-prompt.md
... P1 volatile text in the first lines ...
... P2 5 filler phrases ...
... P5 eager import "@wiki/index.md" ...
prompt_lint: 6 finding(s) in 1 file(s)
```

**`usage_report.py`** ranks where tokens go and gives one hint.

```
$ python tools/usage_report.py examples/usage.sample.jsonl
task                     calls     total   share   avg in  cache
weekly digest                2     11090     72%     5150     0%
Hint: 'weekly digest' sends ~5150 input tokens per call with little caching ...
```

**`compact.py`** shrinks noisy output before it enters a context.

```
$ printf 'build ok\nbuild ok\nbuild ok\nwarn: slow\nerror: boom\n' | python tools/compact.py --head 2 --tail 2
build ok  (x3)
warn: slow
error: boom
```

**`session_budget.py`** models when a fresh session beats a long one (the default is the worst case; add `--cached-share` and `--cache-price` to include caching, which makes the saving much smaller).

```
$ python tools/session_budget.py --turns 60 --per-turn 700
one long session : 1,371,000 input tokens
best split (K=3) : 244,300 input tokens  (82% fewer)
```

Every tool file opens with a plain-language explanation of why it exists, a worked example and the exit codes it uses, and every function has comments on the reasoning, not just the mechanics.

</details>

<h2 align="center"><a id="workflows"></a><img src="docs/images/banners/workflows.svg" width="100%" alt="Workflows"></h2>

Ten routines in [`workflows/`](workflows/) chain the tools for real situations. Each prints a Markdown report and calls no model. Details in [chapter 17](docs/17-workflows.md).

<div align="center">
<img src="docs/images/workflows.svg" width="100%" alt="Ten workflow cards, each listing the tools it chains">
</div>

| Workflow | Use it when | Command |
| --- | --- | --- |
| [`weekly_audit.py`](workflows/weekly_audit.py) | Weekly 20-minute cost review | `python workflows/weekly_audit.py --log usage.jsonl --kb wiki` |
| [`safe_downgrade.py`](workflows/safe_downgrade.py) | Moving a task to a cheaper model | `python workflows/safe_downgrade.py --baseline a.jsonl --candidate b.jsonl ...` |
| [`bulk_job_planner.py`](workflows/bulk_job_planner.py) | Thousands of items for a model | `python workflows/bulk_job_planner.py rows.jsonl --prices prices.json` |
| [`session_hygiene.py`](workflows/session_hygiene.py) | A long agent session is heavy | `python workflows/session_hygiene.py history.jsonl` |
| [`context_diet.py`](workflows/context_diet.py) | The per-request baseline feels big | `python workflows/context_diet.py --guide AGENTS.md --tools tools.json` |
| [`long_doc_qa.py`](workflows/long_doc_qa.py) | One question about a long document | `python workflows/long_doc_qa.py doc.md "question"` |
| [`repair_failed_fields.py`](workflows/repair_failed_fields.py) | Some model-filled fields are invalid | `python workflows/repair_failed_fields.py records.json schema.json` |
| [`cache_decision.py`](workflows/cache_decision.py) | Should this prefix be cached and warmed | `python workflows/cache_decision.py --prefix p.txt --requests 40` |
| [`compression_decision.py`](workflows/compression_decision.py) | Should this text be compressed at all | `python workflows/compression_decision.py guide.md --in-price 1 --out-price 5` |
| [`agent_protocol_audit.py`](workflows/agent_protocol_audit.py) | Are agent messages still compact and readable | `python workflows/agent_protocol_audit.py agent.log` |

Two GitHub Actions ship with them: `cost-gate.yml` blocks pull requests that bloat always-loaded files or break the knowledge base, and `weekly-audit.yml` runs the audit every Monday.

<h2 align="center"><a id="reviewed-by-frontier-models"></a><img src="docs/images/banners/review.svg" width="100%" alt="Reviewed by frontier models"></h2>

<div align="center">
<img src="docs/images/review.svg" width="94%" alt="Four then three frontier models feed a verification step that produces fixes">
</div>

Two audits, both through OpenRouter, both public.

**2.1.0.** The whole 2.0.0 repository went to Claude Fable 5.2, Gemini 4 Neon and GPT 6.2 Astra, with Grok 4.7 as a fourth opinion. They returned 61 findings and 39 technique ideas. We verified each, fixed what held up, and declined what did not.

**2.2.1.** The 2.2.0 additions went back for an adversarial pass: GPT 6.2 Astra, Gemini 4 Neon and Grok 4.7 returned 14 findings each plus bypass payloads. They converged on the same weak spots: agent messages were only checked when written, not when read; there was no replay protection; the clipped-prose tool rewrote code blocks and could flip a rule; two savings were counted twice. All fixed, each with a test that fails on the old behaviour. Claude Fable 5.2 was asked too and never returned a usable answer; chapter 15 says exactly what happened.

Earlier corrections, still true: The biggest corrections: prompt-cache writes can cost more than plain input, the old "50 to 100 sources" wiki threshold was arbitrary, the quote check proves a string exists and not that a claim is supported, and `chars / 4` under-counts code. Method, consensus table and every raw answer: [chapter 15](docs/15-multi-model-review.md) and [`docs/reviews/`](docs/reviews/).

<h2 align="center"><a id="can-cryptic-agent-language-cut-the-bill"></a><img src="docs/images/banners/compact.svg" width="100%" alt="Can cryptic agent language cut the bill?"></h2>

<div align="center">
<img src="docs/images/compact-bars.svg" width="94%" alt="Bars comparing estimated token cost of encodings with plain text: base64 and hex cost several times more">
</div>

Version 2.2.0 researched whether writing context in a cryptic, code-like shorthand, like the agent messages in the 2026 OpenAI and Hugging Face incident, makes inference cheaper. The short answer: the shorthand there was forced by a character-limited channel, and encodings such as base64 cost more tokens, not fewer. What does work is compact but readable output formats, a fixed verb list with short IDs, aliases with a published legend, and signed, logged messages. Evidence, numbers and sources: [chapter 18](docs/18-compact-notation.md).

<h2 align="center"><a id="the-field-guide"></a><img src="docs/images/banners/guide.svg" width="100%" alt="The field guide"></h2>

<div align="center">
<img src="docs/images/shelf.svg" width="100%" alt="Eighteen book spines, one per chapter">
</div>

| # | Chapter | You will learn |
| :-: | --- | --- |
| 1 | [Why context is the bill](docs/01-why-context-costs.md) | Three kinds of tokens, the multiplication problem, measure first |
| 2 | [Tiered loading](docs/02-tiered-loading.md) | Tiers, hot cache, sub-indexes, budgets, one shared knowledge base |
| 3 | [The knowledge-base pattern](docs/03-knowledge-base-pattern.md) | Layout, operations, page format, when not to build one |
| 4 | [Deterministic checks](docs/04-deterministic-checks.md) | Ten lint rules, hooks, keys not prompts, writing your own rule |
| 5 | [Incremental ingest](docs/05-incremental-ingest.md) | Manifest, loop, scheduled runs, bad-source defences |
| 6 | [The cheap-first ladder](docs/06-routing-ladder.md) | Six rungs, reasons to climb, overrides, pure-inference batches |
| 7 | [Cheap fan-out](docs/07-fan-out.md) | Workers, verifier, templates, injection safety |
| 8 | [Caching, ordering, batching](docs/08-caching-and-batching.md) | Prefix caching, prompt order, local result cache |
| 9 | [Failure modes](docs/09-failure-modes.md) | Dead zone, scale, over-pruning, security |
| 10 | [Checklist](docs/10-checklist.md) | Ten-minute, one-hour and weekly wins, red flags, glossary |
| 11 | [Prompt library](docs/11-prompt-library.md) | **62 copy-paste prompts** for setup, ingest, query, review, routing, fan-out, output shaping |
| 12 | [Tips and tweaks](docs/12-tips-and-tweaks.md) | **174 small changes**, each cheap to try and easy to undo |
| 13 | [Recipes](docs/13-recipes.md) | Fifteen end-to-end recipes combining the tools |
| 14 | [Claims and receipts](docs/14-claims-and-receipts.md) | Every bold claim with the command that checks it, and what we do not claim |
| 15 | [Multi-model review](docs/15-multi-model-review.md) | What four frontier models found, what we accepted and what we declined |
| 16 | [Advanced techniques](docs/16-advanced-techniques.md) | The 21 new tools: problem, method, risk, command |
| 17 | [Workflows](docs/17-workflows.md) | Ten chained routines and two GitHub Actions |
| 18 | [Compact notation](docs/18-compact-notation.md) | What cryptic agent language can and cannot save, with sources and a readable signed protocol |

<h2 align="center"><a id="pick-your-starting-point"></a><img src="docs/images/banners/start.svg" width="100%" alt="Pick your starting point"></h2>

<table>
<tr>
<td width="25%" valign="top">

**I have 10 minutes**

Run `prompt_lint.py` and `tokens.py` on your guide. Add the "when not to read" line. [Checklist](docs/10-checklist.md).

</td>
<td width="25%" valign="top">

**I run agents nightly**

Use [recipe 13.2](docs/13-recipes.md): `kb.py status`, exit if empty, ingest only what changed.

</td>
<td width="25%" valign="top">

**I pay a big bill**

Export usage, run `usage_report.py`, fix the top group. [Recipe 13.3](docs/13-recipes.md).

</td>
<td width="25%" valign="top">

**I want the theory**

Start at [chapter 1](docs/01-why-context-costs.md), end at [chapter 9](docs/09-failure-modes.md).

</td>
</tr>
</table>

<h2 align="center"><a id="social-kit"></a><img src="docs/images/banners/social.svg" width="100%" alt="Social kit"></h2>

Everything used to announce 2.0.0 (not re-rendered since), in [`social-kit/`](social-kit/): copy for [X](social-kit/x-thread.md), [LinkedIn](social-kit/linkedin.md) and [Product Hunt](social-kit/producthunt/producthunt.md), plus a cover video, gallery images and five animated icons. Reuse it for your own posts about the repo.

<div align="center">

<a href="social-kit/video/cheap-inference-cover.mp4"><img src="social-kit/video/cover-1280x720.png" width="80%" alt="Cover frame of the 14-second cheap-inference 2.0.0 video. Click to open the MP4."></a>

<sub>Cover video, 1280x720, 14 seconds. Click to open the MP4.</sub>

<br><br>

<img src="social-kit/icons/funnel-240.gif" width="17%" alt="Animated funnel icon">
<img src="social-kit/icons/linter-240.gif" width="17%" alt="Animated linter icon">
<img src="social-kit/icons/ladder-240.gif" width="17%" alt="Animated ladder icon">
<img src="social-kit/icons/cache-240.gif" width="17%" alt="Animated cache icon">
<img src="social-kit/icons/budget-240.gif" width="17%" alt="Animated context diet icon">

</div>

| File | What it is |
| --- | --- |
| [`x-thread.md`](social-kit/x-thread.md) | 5-post thread with alt text |
| [`linkedin.md`](social-kit/linkedin.md) | Main post and two comments |
| [`producthunt/producthunt.md`](social-kit/producthunt/producthunt.md) | Tagline, description, topics, maker comment, reply starters |
| [`producthunt/`](social-kit/producthunt/) | 240 px animated thumbnail and four 1270x760 gallery images |
| [`video/`](social-kit/video/) | Cover MP4 (with and without audio track) and still frame |
| [`icons/`](social-kit/icons/) | Five animated GIF icons at 512 and 240 px |
| [`svg/`](social-kit/svg/) | Four animated SVG illustrations |
| [`gen.py`](social-kit/gen.py) | Regenerates icons, video and gallery from code (needs Pillow and ffmpeg) |

<h2 align="center"><a id="learning-path"></a><img src="docs/images/banners/learn.svg" width="100%" alt="Learning path"></h2>

| If you have | Do this |
| --- | --- |
| **20 minutes** | Read this README, run the Quick start, then read [chapter 1](docs/01-why-context-costs.md). |
| **An afternoon** | Chapters 2, 4, 5 and 6, then run `prompt_lint.py` and `budget.py` on your own guide. |
| **A week** | Build a small knowledge base with `kb.py`, add the hooks from `templates/`, and run the weekly habit in [recipe 13.10](docs/13-recipes.md). |
| **A reading mood** | Read the tools. Start with [`router.py`](tools/router.py) (about 60 lines), then [`dedup.py`](tools/dedup.py), then [`kb.py`](tools/kb.py). |

### How to read a tool in this repo

1. Read the top docstring: why it exists, how it works, one worked example.
2. Read the pure functions first (they take values and return values, and have unit tests).
3. Read `main()` last; it only wires command-line flags to those functions.
4. Open `tests/test_tools.py` and find the tests for that tool: they are executable examples of the expected behaviour.

### Terms used in the README

| Term | Meaning |
| --- | --- |
| **Token** | The unit models read and write; roughly three quarters of an English word. |
| **Always-loaded** | Text sent in every session regardless of the task: guides, memory summaries, hot caches. |
| **Hot cache** | A tiny file of current focus, read first. |
| **Ingest** | Turning a raw source into linked wiki pages. |
| **Manifest** | A record of which source became which pages, at which content hash. |
| **Rung** | A step on the cheap-first ladder, from inline answer (0) to premium model (5). |
| **Prompt caching** | A provider reusing an identical prompt prefix instead of recomputing it. |
| **Fan-out** | Splitting work across parallel workers that return short summaries. |

<h2 align="center"><a id="what-is-in-this-repo"></a><img src="docs/images/banners/repo.svg" width="100%" alt="What is in this repo"></h2>

```
cheap-inference/
├── README.md, CHANGELOG.md, VERSION
├── docs/            18 chapters (+ docs/reviews: raw model audits) + animated and static SVG illustrations (docs/images/)
├── tools/           40 stdlib-only Python tools
├── workflows/       10 chained routines (docs/images/build_art.py regenerates all artwork)
├── social-kit/      announcement copy, cover video, gallery, animated icons
├── templates/       AGENTS.md, hot.md, ingest skill, post-edit and session-start hooks
├── examples/        sample-kb (clean), broken-kb (every error), budget, price, log and lane samples
├── tests/           151 unit and smoke tests
└── .github/         CI on Python 3.10 and 3.12, cost gate, weekly audit
```

<h2 align="center"><a id="honest-limits"></a><img src="docs/images/banners/limits.svg" width="100%" alt="Honest limits"></h2>

- Token counts are estimates (per-kind ratios, characters / 4 for prose). Use your provider's counter, or calibrate with `token_calibrate.py`.
- No real prices are shipped. `examples/prices.example.json` holds placeholders; fill in your own.
- The linter checks structure and quotes, not truth. A wrong source makes a faithfully wrong wiki.
- Whether a wiki pays off depends on your numbers: compute it with `wiki_roi.py`. Chapter 9 lists where else this breaks.
- We do not promise a percentage saving. Measure yours with `usage_report.py` before and after.

<h2 align="center"><a id="faq"></a><img src="docs/images/banners/faq.svg" width="100%" alt="FAQ"></h2>

<details>
<summary><strong>Does this work with any model or agent tool?</strong></summary>
<br>
Yes. The tools are plain Python over plain files. The templates are written for agent tools that read a guide file and support hooks, but the ideas apply to any setup.
</details>

<details>
<summary><strong>Will cutting context make answers worse?</strong></summary>
<br>
It can, if you trim blindly. The rules are built to cut waste, not substance: trim the always-loaded layer first, keep an escalation path, and never trim safety instructions. See chapter 9.
</details>

<details>
<summary><strong>Why not just use retrieval?</strong></summary>
<br>
Retrieval rediscovers knowledge on every question. A maintained wiki pays for synthesis once, at ingest. For few sources or few questions retrieval wins; `wiki_roi.py` computes the crossover from your own numbers.
</details>

<details>
<summary><strong>Where do I get prices?</strong></summary>
<br>
From your providers' current pricing pages. They change often, so none are hard-coded here.
</details>

<h2 align="center"><a id="contributing"></a><img src="docs/images/banners/contribute.svg" width="100%" alt="Contributing"></h2>

Standard library only, commented generously, tested, and never inventing numbers. See [CONTRIBUTING.md](CONTRIBUTING.md). If a receipt fails on your data, open an issue with the command and its output.

## Licence

MIT. See [LICENSE](LICENSE).

<div align="center">

<br>

**Built by [Paul Fleury](https://github.com/paulfxyz) in Lisbon, with AI.**

<sub>If this saved you tokens, a star helps others find it.</sub>

</div>
