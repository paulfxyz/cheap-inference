# The audit prompt for the 2.2.0 additions (verbatim)

Sent to every model with the new chapter, six tools, two workflows and their tests appended after the last line.

## System message

You are a rigorous, adversarial reviewer: security engineer, tokenizer expert and Python maintainer in one. Be concrete and concise. Output valid JSON only, no markdown fences.

## User message

```text
Below is the NEW material of version 2.2.0 of an open-source repository ('cheap-inference', Python standard library only): a chapter on 'compact notation' (can cryptic, code-like agent language cut inference cost?), six tools, two workflows and their tests. Verify it, hunt for bugs and make it bulletproof.

Check, with evidence from the code or text:
1. CORRECTNESS BUGS: logic errors, wrong maths (net saving, break-even, legend cost), regex mistakes, lossless round-trip violations (codebook), crashes on edge input (empty, unicode, huge, binary), exit codes.
2. SECURITY of agent_msg.py and opacity_audit.py: replay, reflection, missing nonce/timestamp, field-injection, key handling, truncated HMAC length, verb allow-list, readable-body check bypasses (how could an adversary smuggle encoded or hidden content past scan_line? list concrete payloads), false-negative and false-positive rates.
3. telegraph.py: any input where the guards fail and meaning flips (negations, modals, conditionals, 'only', units, code in indented blocks, non-English).
4. CLAIM ACCURACY in the chapter: anything overstated, unsupported, mis-attributed, or missing a caveat (incident facts, research numbers, tokenizer claims). Quote the phrase.
5. MISSING pieces needed to make this robust: tests to add, features, docs.

Return JSON of this exact shape (max 14 findings, ordered by severity; keep each field short):
{"findings":[{"id":str,"severity":"high|medium|low","area":"correctness|security|telegraph|claims|missing","file":str,"evidence":str,"fix":str}],
 "bypass_payloads":[{"target":str,"payload":str,"why":str}],
 "tests_to_add":[str],
 "keep":[str]}

CONTENT:
[the 2.2.0 additions are appended here]
```

To keep responses within limits, Grok 4.7 received the same material in two halves (security; correctness and claims) with a cap of 7 findings each. Claude Fable 5.2 was asked as well (full, then in halves); see chapter 15 for why it is not in the results.
