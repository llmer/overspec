# overspec

A linter for over-specified `CLAUDE.md` / agent system-prompts. It flags the instructions a capable model no longer needs — the ones you can **delete**, not just relocate.

Rides the "smarter models need less direction" thesis: Anthropic cut Claude Code's own system prompt ~80% because capable models don't need the volume. `overspec` measures that tax on *your* instructions.

It's the delete-companion to [skill-slim](https://github.com/llmer/skill-slim) (which *relocates* `SKILL.md` weight to progressive-disclosure files). No dependencies beyond Python 3.

## What it flags

Every line loads into context on every turn. `overspec` reports the deterministic smells of over-specification:

| Signal | Meaning |
|---|---|
| `total_tokens_est` | chars/4 of the whole file — the weight you pay every turn |
| `generic_boilerplate_lines` | phrases current models do by default ("think step by step", "be concise", "write clean code", "don't hallucinate", …) — high-confidence deletes |
| `directive_lines` | dense `always/never/must` constraint lists (markdown-aware: catches `- **NEVER …**`) |
| `caps_directives` | SHOUTING directives (ALWAYS/NEVER/CRITICAL) — volume a capable model doesn't need |
| `emphasis_markers` | `**bold**` / ❌✅ restatement — repeating for emphasis is over-specification |

## Usage

```
python3 overspec.py path/to/CLAUDE.md [more.md ...]
```

JSON on stdout, a summary table at the end, sorted most-over-specified first.

## Honest framing: it's a linter, not a magic "cut 80%" button

`overspec` surfaces the *candidates*. It does **not** auto-compute your cut, because deleting over-specification is a judgment call — the same judgment that got Anthropic their 80%. Anyone claiming a tool auto-deletes N% of your prompt safely is overselling. The real value is the loop: **audit → slim → adversarial-review → restore the load-bearing few.**

## Proof (a real experiment, honest result)

We audited a real bloated `CLAUDE.md` ([K-Dense-AI/claude-scientific-writer](https://github.com/K-Dense-AI/claude-scientific-writer), MIT), then tested whether slimming it actually helps or hurts. Full write-up + files in [`examples/scientific-writer/`](examples/scientific-writer/).

```
$ python3 overspec.py examples/scientific-writer/original.md examples/scientific-writer/slim.md

original.md   ~ 5814 tok  generic:  4  directives: 18  CAPS: 20  emph:126
slim.md       ~ 1686 tok  generic:  0  directives:  0  CAPS:  0  emph:  4
```

- **74% cut on the first pass**, and a **7/7 behavioral-equivalence probe** (same LaTeX default, citation policy, save-location, Nature count, infographic exception, completion behavior, tool choice) — the cut content wasn't load-bearing.
- **Then an independent cross-model adversarial review (OpenAI codex / gpt-5.6-sol)** tried to refute "behavior-preserving" — and *found real regressions* a same-model reviewer missed, including a citation-rule change (`DOI` vs `DOI or URL`).
- **v2 restored the flagged load-bearing few → 70% cut, and codex re-review confirmed "behavior-preserving versus the original."**

That's the honest headline: ~70% of a bloated `CLAUDE.md` is genuinely cuttable with behavior intact — but a *blind* slim introduces real regressions, and cross-model review catches what same-model review can't. The loop is the product.

## Caveats

- Token counts are a `chars/4` approximation, not a real tokenizer — use for relative ranking, not billing.
- The generic-phrase list is a starting heuristic; tune it to your stack.
- One file, a handful of probes — an honest proof-of-concept, not a benchmark.

## License

MIT (code). The example `original.md` is MIT, from its source repo — see [`examples/scientific-writer/ATTRIBUTION.md`](examples/scientific-writer/ATTRIBUTION.md).
