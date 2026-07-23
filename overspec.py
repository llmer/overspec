#!/usr/bin/env python3
"""overspec — audit a CLAUDE.md / system-prompt for over-specification a modern
model no longer needs. Rides the "smarter models need less direction" thesis:
you can often DELETE (not just relocate) instructions the model now does by default.

This is the delete-companion to skill-slim (which relocates SKILL.md weight).
Token estimate is chars/4 (approximate, tokenizer-free). No dependencies.

Usage: overspec.py <CLAUDE.md> [more.md ...]
"""
import sys, re, os, json

APPROX_CHARS_PER_TOKEN = 4

# Phrases current frontier models handle by default. A hit is high-confidence
# "likely deletable" — the model does this without being told.
GENERIC_PHRASES = [
    r"\bthink step[- ]by[- ]step\b",
    r"\blet'?s think\b",
    r"\byou are a (?:helpful|world[- ]class|senior|expert|professional)\b",
    r"\bas an ai\b",
    r"\bdo(?:n'?t| not) hallucinate\b",
    r"\bbe (?:concise|clear|helpful|accurate|honest|thorough|professional)\b",
    r"\bwrite (?:clean|readable|maintainable|idiomatic|production[- ]ready) code\b",
    r"\badd (?:comments|error handling|docstrings)\b",
    r"\bhandle (?:errors|edge cases) (?:gracefully|properly)\b",
    r"\bmake sure (?:to|that)\b",
    r"\bplease (?:make sure|ensure|remember)\b",
    r"\bfollow best practices\b",
    r"\bif you (?:are )?(?:un)?sure\b",
    r"\btake your time\b",
    r"\bdouble[- ]check\b",
    r"\bvery important\b",
    r"\bdo your best\b",
    r"\bhigh[- ]quality\b",
]

# Imperative constraint markers — dense "always/never/must" lists are a classic
# over-specification smell for capable models. Matched after stripping markdown
# emphasis (-, *, #, >, **bold**, emoji) so `- **NEVER ask...**` still counts.
DIRECTIVE = re.compile(
    r"^(?:you (?:must|should|will)|always|never|do not|don'?t|"
    r"ensure|make sure|must|important|note|remember|critical)\b",
    re.IGNORECASE,
)
# CAPS/bold intensity — SHOUTING directives and ❌✅ restatement are a smell the
# 80%-cut thesis targets directly (capable models don't need the volume).
CAPS_DIRECTIVE = re.compile(r"\b(?:ALWAYS|NEVER|MUST|CRITICAL|IMPORTANT|DO NOT|NEVER EVER|ZERO TOLERANCE)\b")
EMPHASIS = re.compile(r"\*\*[^*]+\*\*|❌|✅|⚠️|🚨")

def _strip_md(ln):
    s = re.sub(r"^[\s>#*\-•]+", "", ln)            # leading bullets/heading/quote marks
    s = re.sub(r"^\*\*|\*\*$", "", s.strip())       # surrounding bold
    s = re.sub(r"^[❌✅⚠️🚨]+\s*", "", s)              # leading status emoji
    return s.strip()


def est(s):
    return round(len(s) / APPROX_CHARS_PER_TOKEN)


def analyze(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    lines = text.splitlines()
    total = est(text)

    generic_hits, generic_chars = [], 0
    for i, ln in enumerate(lines, 1):
        for pat in GENERIC_PHRASES:
            if re.search(pat, ln, re.IGNORECASE):
                generic_hits.append((i, ln.strip()[:100]))
                generic_chars += len(ln)
                break

    directive_lines = [l for l in lines if DIRECTIVE.match(_strip_md(l))]
    caps_hits = len(CAPS_DIRECTIVE.findall(text))
    emphasis_hits = len(EMPHASIS.findall(text))
    example_blocks = re.findall(r"```.*?\n(.*?)```", text, re.DOTALL)
    example_chars = sum(len(b) for b in example_blocks)
    for_example = len(re.findall(r"\b(?:for example|e\.g\.|such as|for instance)\b", text, re.I))

    # Deletable estimate: generic-boilerplate lines are high-confidence cuts;
    # count collapsible duplicate examples (keep one canonical, cut the rest).
    collapsible_example_chars = example_chars - (len(example_blocks[0]) if example_blocks else 0) \
        if len(example_blocks) > 1 else 0
    deletable = est(str("x" * (generic_chars + max(0, collapsible_example_chars))))
    pct = round(100 * deletable / total) if total else 0

    flags = []
    if len(generic_hits) >= 3:
        flags.append(f"{len(generic_hits)} generic-boilerplate lines a modern model does by default")
    if len(directive_lines) >= 15:
        flags.append(f"{len(directive_lines)} always/never/must directives (dense constraint list)")
    if caps_hits >= 8:
        flags.append(f"{caps_hits} SHOUTING directives (ALWAYS/NEVER/CRITICAL) — volume the model doesn't need")
    if emphasis_hits >= 15:
        flags.append(f"{emphasis_hits} bold/❌✅ emphasis markers — restating for emphasis is over-specification")
    if len(example_blocks) >= 4:
        flags.append(f"{len(example_blocks)} example blocks (collapse duplicates to one canonical case)")
    if total > 1500:
        flags.append(f"~{total} tok loaded every turn (smarter models need less; consider a hard cut)")

    return {
        "file": os.path.join(os.path.basename(os.path.dirname(os.path.abspath(path))), os.path.basename(path)),
        "total_tokens_est": total,
        "generic_boilerplate_lines": len(generic_hits),
        "directive_lines": len(directive_lines),
        "caps_directives": caps_hits,
        "emphasis_markers": emphasis_hits,
        "example_blocks": len(example_blocks),
        "for_example_markers": for_example,
        "est_deletable_tokens": deletable,
        "est_reduction_pct": pct,
        "flags": flags,
        "sample_generic": generic_hits[:8],
    }


def main():
    if len(sys.argv) < 2:
        print("usage: overspec.py <CLAUDE.md> [...]"); sys.exit(2)
    results = [analyze(p) for p in sys.argv[1:]]
    results.sort(key=lambda r: r["est_reduction_pct"], reverse=True)
    print(json.dumps(results, indent=2))
    print("\n=== summary (most over-specified first) ===")
    results.sort(key=lambda r: (r["caps_directives"] + r["directive_lines"] + r["generic_boilerplate_lines"]), reverse=True)
    for r in results:
        print(f"{r['file']:32} ~{r['total_tokens_est']:>5} tok  "
              f"generic:{r['generic_boilerplate_lines']:>3}  directives:{r['directive_lines']:>3}  "
              f"CAPS:{r['caps_directives']:>3}  emph:{r['emphasis_markers']:>3}")


if __name__ == "__main__":
    main()
