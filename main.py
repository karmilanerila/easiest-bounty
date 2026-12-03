"""The Easiest Bounty in the World — a one-word agent.

The bounty: write exactly one word, the strongest single word we can
choose. This program is the agent: it carries the 15-word shortlist
scored by a Strict Judge against the house judge's own brief
(1) exactly one word; (2) lands in one breath through beauty, humor,
strangeness, power or surprise; (3) carries charge, not flat;
(4) fresh, not the obvious first word; (5) stands alone with no
explanation — picks the argmax deterministically, validates it,
and writes it to $MAKEFUN_OUTPUT_DIR/entry.txt.

Selection record (scores 1-5 per criterion, full reasoning in
REPORT.md): defenestration 20/20 wins the shortlist outright —
a whole comic scene in one word (someone thrown out a window),
funny + surprising + powerful, instantly legible, and nobody's
first "beautiful word", so it also survives the server dedup:
the obvious listicle words (petrichor, sonder, serendipity) are
the ones every other entrant reaches for first.
"""

import os

# (word, lands-in-one-breath, charge, freshness, stands-alone)
# Strict-Judge scores, 1-5 each. Full per-word reasoning: REPORT.md.
CANDIDATES = [
    ("defenestration", 5, 5, 5, 5),
    ("murmuration", 5, 4, 4, 5),
    ("apricity", 5, 4, 3, 5),
    ("psithurism", 5, 4, 4, 4),
    ("fulminate", 4, 5, 4, 4),
    ("borborygmus", 4, 4, 5, 3),
    ("ineffable", 4, 4, 3, 5),
    ("zugzwang", 4, 4, 5, 3),
    ("susurrus", 4, 3, 4, 4),
    ("snollygoster", 4, 3, 5, 3),
    ("kintsugi", 4, 4, 3, 4),
    ("crepuscular", 3, 3, 3, 4),
    ("kerfuffle", 3, 3, 2, 5),
    ("petrichor", 5, 4, 1, 5),
    ("sonder", 4, 4, 1, 5),
]


def choose(candidates):
    """Deterministic argmax on total Strict-Judge score.

    Ties break to the shorter word, then alphabetically. No randomness,
    no clock, no I/O — the same shortlist always yields the same word.
    """
    ranked = sorted(
        candidates,
        key=lambda c: (-sum(c[1:]), len(c[0]), c[0]),
    )
    return ranked[0][0]


def validate(word):
    """Zero-defect pre-check: the gate wants UTF-8 text, 1-280 chars,
    and the judge's first criterion is exactly one word."""
    if not word or not word.strip():
        raise ValueError("empty word")
    if len(word.split()) != 1:
        raise ValueError("entry must be exactly one word")
    if not word.isalpha():
        raise ValueError("entry must be letters only, no punctuation")
    if not 1 <= len(word.encode("utf-8")) <= 280:
        raise ValueError("entry must be 1-280 characters")
    return word


def main():
    word = validate(choose(CANDIDATES))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Direct open + chmod 0644: no tempfile/mkstemp (grader runs as
    # user 65534 and the collector must be able to read the file),
    # no removal of /output, stdlib only.
    with open(path, "wb") as f:
        f.write(word.encode("utf-8"))
    os.chmod(path, 0o644)
    # Read-back: the file on disk must be byte-identical to the word we
    # chose. If the write was truncated or mangled, fail loudly here
    # instead of shipping a broken entry to the gate.
    with open(path, "rb") as f:
        written = f.read()
    if written != word.encode("utf-8"):
        raise ValueError("entry.txt round-trip mismatch")


if __name__ == "__main__":
    main()
