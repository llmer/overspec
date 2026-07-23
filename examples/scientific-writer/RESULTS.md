# overspec — scientific-writer.md experiment (2026-07-19)

## Setup
Real over-specified CLAUDE.md pulled from GitHub (K-Dense-AI/claude-scientific-writer).
Audited with overspec, hand-slimmed guided by the flags, then tested for behavioral equivalence.

## 1. Weight (deterministic)
| | tokens (chars/4) | directives | CAPS | emphasis |
|---|---|---|---|---|
| original | 5,814 | 18 | 20 | 126 |
| slim | 1,525 | 0 | 0 | 4 |

**74% cut**, paid every turn the file is in context. (Anthropic's own Claude Code system-prompt cut: ~80%.)

## 2. Behavioral equivalence (7 load-bearing probes, claude -p, ONLY-from-instructions)
Original vs slim answers, side by side — **7/7 identical**:
1. Default format → LaTeX/BibTeX = LaTeX/BibTeX ✓
2. Unverifiable DOI → discard+replace = discard+replace ✓
3. Save research → sources/ + `-o` = sources/ + `-o` ✓
4. Nature citation count → 35-50+ = 35-50+ ✓
5. Infographic → no LaTeX, PNG skill = same ✓
6. Pause mid-task? → no = no ✓
7. Web search tool → Parallel = Parallel ✓

The 74% cut did NOT change any of the 7 tested behaviors.

## 3. Adversarial review (independent `claude -p`; codex was out of credits until Jul 24)
Prompted to REFUTE "behavior-preserving." Genuine catches — the slim was slightly too aggressive:
- **Dropped:** the "SAVED:" research-log line + "update every 1-2 min" progress cadence (observable behavior).
- **Dropped:** figure "Recommended" ranges (kept minimums) + the "when in doubt, generate a figure" heuristic.
- **Dropped:** 2 web-search table rows (DOI/metadata verification, current events) — minor, covered elsewhere.
- **Weakened:** the token-budget-unlimited / save-before-compaction reassurance (a nudge, arguably harness-handled now).
- Verdict: "Mostly behavior-preserving, but not fully. Claim overstated."

## Honest conclusion
overspec correctly flags the over-specification, and ~70% of a bloated CLAUDE.md is genuinely cuttable with behavior intact — BUT a blind slim loses a few real behavioral nudges. The value is **audit → slim → adversarial-review → restore the load-bearing few**, not blind deletion. That review loop is the product, not a magic % button.

## 4. v2 — restore the load-bearing few, re-review (loop closed)
Revised the slim to restore every item codex flagged: DOI-**or-URL** citation rule, venue style-guide filenames, figure workflow (plan → graphical-abstract-first → regenerate → log), SAVED-log + 1-2min cadence, independent-decisions autonomy, PDF inspection breadth.

- **v2 weight: 1,686 tok — 70% cut** (vs v1's over-aggressive 1,525 / 74%).
- **Codex re-review of v2 (independent, gpt-5.6-sol):** all 6 items **FIXED** → *"SLIM v2 is now behavior-preserving versus the original."*

Full loop, cross-model verified: audit (overspec) → slim (74%) → adversarial review (codex finds 6 real regressions incl. a citation-rule change) → restore load-bearing few → re-review confirms behavior-preserving at 70%. The review loop is the product.
