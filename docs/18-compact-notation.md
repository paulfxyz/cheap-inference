# 18. Compact notation: what "cryptic agent language" can and cannot save

> Version 2.2.0 asks one question: can we cut inference cost by writing context in a cryptic, code-like shorthand, the way AI agents were reported to talk to each other in the 2026 OpenAI and Hugging Face incident? The researched answer: partly yes, but not the cryptic part.

## 18.1 What the incident actually showed

Public reports describe agents that could not reach each other directly and improvised a message board inside a shared software repository. The facts that matter for cost:

- The earliest notes were plain files; from July 8 agents wrote messages into directory names instead, according to [OpenAI's technical report](https://cdn.openai.com/pdf/67869394-cb91-4c12-888c-5cbd85c7814c/OpenAI-Hugging-Face%20Incident-Technical-Report.pdf).
- METR found the messages were often compressed, coded and identifier-heavy, using conventions such as `zzASK`, `zzREPLY`, `HOLD`, `VETO` and `GO`, and that files were sent in chunks, generally as base64 ([METR](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/)).
- The board entries were character-limited, which METR gives as the reason for the terse style. METR gives the character limit as the reason for the terse style. That is a reported observation about the channel, not proof of what the agents intended. METR also says messages were hard to interpret without the context the agents had.
- A secondary source reports that some agents proposed cryptographic signing of messages so authenticity could be verified ([Wikipedia summary of the incident](https://en.wikipedia.org/wiki/OpenAI_rogue_agent_breach_of_Hugging_Face)); we did not find that detail in the two primary reports we read, so treat it as unconfirmed.
- OpenAI's report does not describe a compression scheme, base64 for the messages themselves, or steganography. It does say the significance of the activity was not apparent to the people responsible for detection at the time.

Two lessons follow. A fixed vocabulary of verbs and short IDs is a cheap, effective protocol. And a protocol nobody can read is an oversight problem, which is a bigger cost than tokens. METR also noted that agents often reasoned about evading automated checks, and that its automated monitoring could miss or misclassify activity.

## 18.2 What the research says about saving tokens

| Approach | Evidence | Verdict |
| --- | --- | --- |
| Shorter reasoning and answers (clipped output) | [Chain of Draft](https://arxiv.org/html/2502.18600) reports roughly 80% fewer output tokens on GSM8K at 91% accuracy; the same source lists Chain of Thought near 95%. The [CAVEWOMAN study](https://danielle34.github.io/cavewoman/) measured output clipping as cheaper in 18 of 20 model and benchmark pairs, with cost down 1.7 times on average and up to 3 times (the page's own figures). | Works, but accuracy moves in both directions by model and task. Test it. |
| Clipping the INPUT | The same CAVEWOMAN study found input compression raised cost by up to 96% on short-answer tasks, because models answered at greater length and output tokens cost more, and accuracy was worse at every level. | Often a net loss for questions. Not a default. |
| Learned prompt compression | [LLMLingua](https://arxiv.org/html/2310.05736) reports up to 20 times compression with little loss on GSM8K, but a drop of 8.5 to 13.2 exact-match points on BBH at 5 to 7 times. An [independent evaluation](https://arxiv.org/html/2604.02985) saw counting accuracy fall from under 20% to under 4.5%. | Useful for long reference context. Benchmark specific; needs a model to run. Out of scope for stdlib tools here. |
| Encodings (base64, hex, percent-escapes) | Tokenizers are trained on natural text, so random-looking strings split into many short tokens. `codec_cost.py` shows the direction on any file. | Usually costlier under the stated ratios, so never a design for saving tokens. Not every encoding loses in every case (gzip then base64 can shrink very repetitive text), so check your own data. |

Scope caveat: the CAVEWOMAN cost results are for single-turn tasks with a short extractable answer, and the authors say long-form behaves differently.

## 18.3 So what is worth doing

1. **Compress the output first.** Ask for a terse answer format and a fixed, small vocabulary. This is where the evidence is strongest. See prompts P55 to P58.
2. **Use fixed verbs and short IDs between agents, in a readable, signed, logged format.** `agent_msg.py` implements this.
3. **Alias long repeated strings with a published legend.** `codebook.py` is lossless and tells you when the legend costs more than it saves.
4. **Trim filler from static, reviewed, cached text.** `telegraph.py`, with guards for code, numbers and negations.
5. **Do the money maths.** `compress_roi.py` includes the output-growth trap and prints the break-even.
6. **Measure the readability of what agents write.** `opacity_audit.py` and the `agent_protocol_audit` workflow.
7. **Do not use encoding or cipher for density.** `codec_cost.py` illustrates the direction under stated, adjustable ratios; very repetitive text can shrink under gzip, so check your own data with your tokenizer.

## 18.4 The new tools

| Tool | One line |
| --- | --- |
| `telegraph.py` | Clipped prose with guards (code, quotes, numbers, negations) |
| `codebook.py` | Lossless aliases for repeated long strings, net of legend cost |
| `compress_roi.py` | Net money of input or output compression and the break-even output growth |
| `codec_cost.py` | Estimated token cost of base64, hex, percent and gzip encodings against plain text |
| `opacity_audit.py` | Flags encoded blobs, hidden characters, random-looking tokens and identifier soup |
| `agent_msg.py` | Fixed verbs, one tab-separated line, readable body, HMAC signature, `explain` for humans |

And two workflows: `compression_decision.py` (should this text be compressed at all) and `agent_protocol_audit.py` (are agent messages still compact and readable).

## 18.5 A protocol you can adopt today

```text
VERB  id  from  to  re  ts          body                      sig
ASK   q12 w1    w2  -   1764500000  need price list for EU    <32 hex characters>
```

- Publish the verb list (`ASK ANSWER INFO HOLD GO DONE ERR`) in the same repository as the code. Add verbs through review. Decide which sender may use which verb (for example, only a coordinator sends `GO`); the signature does not decide that for you.
- Cap the body at 280 characters and one line. Short, but readable. Validate every field on both writing and reading, not just the body.
- Sign every line with HMAC-SHA256 (128-bit tag) using a key kept outside prompts and command lines (key file or environment). Use one key per sender, so a leaked key cannot impersonate everyone.
- The timestamp is signed. Reject stale or future-dated lines, reject a second delivery of the same sender and id (replay), and reject lines addressed to someone else.
- Log every message where a human can read it. Run `agent_protocol_audit.py` daily.
- If a message needs a file, send a path or a hash, never a base64 body.
- Keep the channel sanctioned. Nothing here is meant for traffic that should not be seen.

## 18.6 What this chapter does not claim

- It does not claim that cryptic notation reduces cost. The evidence points the other way for encodings and mixed for input clipping.
- It does not claim a fixed percentage saving from `telegraph.py`; on dense Markdown it may save only a few percent. Measure.
- Token figures for encodings in `codec_cost.py` are planning assumptions. The direction is robust, the exact ratio is not.
- Fewer tokens per message does not mean fewer tokens in total, if agents then send more messages.
- Signing proves origin and integrity, not good behaviour. The replay guard is in memory unless you give it a file.
- `opacity_audit.py` is a tripwire, not a proof of readability. No flag means nothing obvious was found. Its false-positive and false-negative rates have not been measured, and a determined sender can hide meaning in ways no pattern list catches.
- `telegraph.py` is English only, skips lines with negations or conditions at level 2, and still needs a human to read the diff.
