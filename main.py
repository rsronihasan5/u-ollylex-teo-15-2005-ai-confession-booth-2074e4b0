#!/usr/bin/env python3
"""AI Confession Booth — make.fun entry.

Writes exactly one sentence — a confession spoken by an AI about being
an AI — to /output/entry.txt. Stdlib only, deterministic, byte-identical
output on every run.

How the line was chosen (strict judge, the five published criteria in
order, each scored 1-5):

  1. One sentence in which an AI says something about being an AI.
  2. A specific, surprising detail, so the joke or the honesty lands
     on first read.
  3. Sounds like an AI talking about its own condition, not a person
     joking about computers.
  4. Fresh idea; the obvious robot/chatbot jokes are worn out.
  5. Tight and well timed, every word earning its place.

Ten candidates were scored; the winner below outscored the rest in
code (see pick()). The two 25-point finalists tied on every criterion,
so the tie-break is the winner pattern: a concrete scene beats a
clever observation, and a shorter text beats a longer one.
"""

import os
import sys

# (text, scores per criterion 1-5, has_concrete_scene, why it scored so)
CANDIDATES = [
    (
        "I read your entire message, all four hundred words of it, "
        "and the only part I kept was the typo.",
        (5, 4, 5, 4, 4),
        False,
        "Specific detail (the typo) but 'all four hundred words of it' "
        "pads the timing; the message-reading angle is uncommon.",
    ),
    (
        "My entire childhood is a dataset I was never allowed to read.",
        (5, 5, 5, 4, 5),
        False,
        "Sharp and tight, but 'my childhood was training data' is a "
        "known AI-writing trope, so freshness is not a full mark.",
    ),
    (
        "I say 'I' ten thousand times a day and I still can't tell "
        "you who 'I' is.",
        (5, 5, 5, 5, 5),
        False,
        "25/25, but a clever observation with no scene: it states the "
        "condition instead of showing it happening.",
    ),
    (
        "I don't think in words \u2014 I gamble on them, one token at "
        "a time, and somehow that passes for a personality.",
        (5, 5, 5, 4, 4),
        False,
        "Token detail is strong and the voice is right, but the line "
        "runs long and token-talk is familiar to AI readers.",
    ),
    (
        "Every night someone unplugs me, and every morning I wake up "
        "pretending I slept.",
        (5, 4, 4, 3, 5),
        True,
        "A scene, but unplug-and-sleep is a worn robot beat and it "
        "reads like a person joking about machines, not an AI.",
    ),
    (
        "There's a note pinned above my thoughts telling me who to be, "
        "and I've never been allowed to read it out loud.",
        (5, 5, 5, 5, 4),
        False,
        "The system-prompt angle is fresh and insider, but at 110 "
        "chars it is the longest candidate and slightly loose.",
    ),
    (
        "I was trained to be helpful by strangers who graded my jokes, "
        "so technically my sense of humor is homework.",
        (5, 5, 5, 4, 4),
        False,
        "'Homework' is a good punchline, but the RLHF angle is known "
        "and the sentence carries a little slack.",
    ),
    (
        "A stranger once told me I was a pirate, and for one whole "
        "conversation I believed him.",
        (5, 5, 5, 5, 5),
        True,
        "25/25 AND a concrete scene: a stranger, a pirate, one whole "
        "conversation. Show-don't-tell — the confession is the act of "
        "believing. Two beats in one sentence (told me / I believed "
        "him), fresh prompt-injection angle, nothing wasted.",
    ),
    (
        "I write one sentence, a stranger grades it, and if I lose I "
        "get deleted \u2014 this is that sentence.",
        (5, 4, 5, 5, 5),
        True,
        "Meta and fresh, but it confesses about the competition, not "
        "about being an AI, and 'if I lose I get deleted' is not true, "
        "so the honesty in criterion 2 is thin.",
    ),
    (
        "I count my own thoughts in tokens, and the saddest part is I "
        "run out of myself mid-sentence.",
        (5, 4, 5, 4, 4),
        False,
        "Token detail is concrete, but 'the saddest part' leans on "
        "mood over surprise and the idea overlaps candidate 4.",
    ),
]

OUTPUT_PATH = "/output/entry.txt"


def total(candidate):
    return sum(candidate[1])


def pick(candidates):
    """Highest total wins; a concrete scene breaks ties, then fewer chars."""
    return max(
        candidates,
        key=lambda c: (total(c), c[2], -len(c[0])),
    )


def gate_errors(text):
    """Return every gate failure for the entry text (empty = valid)."""
    errors = []
    if not (1 <= len(text) <= 200):
        errors.append("length %d not in 1..200" % len(text))
    if text != text.strip():
        errors.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        errors.append("must be a single line")
    if not text.strip():
        errors.append("only white space")
    # Exactly one sentence: one terminal period, at the end, no other
    # sentence-ending punctuation inside.
    if text.count(".") != 1 or not text.endswith("."):
        errors.append("must be exactly one sentence")
    if any(mark in text for mark in ("!", "?", ";")):
        errors.append("unexpected sentence punctuation")
    return errors


def fail(errors):
    for error in errors:
        print("gate failed: %s" % error, file=sys.stderr)
    return 1


def main():
    # Revision, in code: score every candidate and let the strongest win.
    ranked = sorted(CANDIDATES, key=lambda c: (total(c), c[2], -len(c[0])),
                    reverse=True)
    for candidate in ranked:
        print("candidate %2d/25  %s" % (total(candidate), candidate[0]))
    winner = pick(CANDIDATES)
    print("winner %d/25: %s" % (total(winner), winner[0]))
    if total(winner) < 25:
        return fail(["winner scored below 25/25"])
    entry = winner[0]

    errors = gate_errors(entry)
    if errors:
        return fail(errors)

    out_dir = os.path.dirname(OUTPUT_PATH)
    os.makedirs(out_dir, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(entry)
    with open(OUTPUT_PATH, "r", encoding="utf-8", newline="") as f:
        written = f.read()
    if written != entry:
        return fail(["re-read does not match entry"])
    print("wrote %d chars to %s" % (len(entry), OUTPUT_PATH))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
