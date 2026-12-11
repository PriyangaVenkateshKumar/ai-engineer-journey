"""data.py - make a small, synthetic English corpus (no downloads, no copyright).

Why synthetic? Because we KNOW the grammar rules that generated it, so we can
test whether the model learned them. The trickiest rule is subject-verb
agreement across a gap:

    the cat that sees the dogs is happy .      (is, because of "cat")
    the cats that see the dog are happy .      (are, because of "cats")

The word right before the verb ("dogs" / "dog") points the WRONG way, so a
model that only looks one word back (a bigram) cannot get this right.
Attention can: it can look back at the real subject.
"""
import random

NOUNS = {  # singular -> plural
    "cat": "cats", "dog": "dogs", "bird": "birds", "girl": "girls",
    "boy": "boys", "teacher": "teachers", "robot": "robots", "farmer": "farmers",
}
VERBS = {  # singular (he/she/it) -> plural (they)
    "sees": "see", "likes": "like", "chases": "chase", "helps": "help", "follows": "follow",
}
ADJS = ["happy", "sleepy", "hungry", "small", "big", "kind", "loud"]
PLACES = ["mat", "roof", "bench", "hill", "boat"]


def noun_phrase(rng):
    """Return (words, is_plural) such as (['the', 'cats'], True)."""
    sing = rng.choice(list(NOUNS))
    plural = rng.random() < 0.5
    return ["the", NOUNS[sing] if plural else sing], plural


PAST = {"sees": "saw", "likes": "liked", "chases": "chased", "helps": "helped", "follows": "followed"}
SAME_VERB_FORM = False   # Section 13: True makes every verb past tense, so the verb no longer gives away the number


def verb(rng, plural):
    s = rng.choice(list(VERBS))
    if SAME_VERB_FORM:
        return PAST[s]
    return VERBS[s] if plural else s


def sentence(rng):
    """One sentence from one of four templates, ending with '.'."""
    kind = rng.random()
    subj, pl = noun_phrase(rng)
    be = "are" if pl else "is"
    if kind < 0.25:                      # the cat is happy .
        words = subj + [be, rng.choice(ADJS)]
    elif kind < 0.50:                    # the cat chases the dog .
        obj, _ = noun_phrase(rng)
        words = subj + [verb(rng, pl)] + obj
    elif kind < 0.65:                    # the cats sat on the roof .
        words = subj + ["sat", "on", "the", rng.choice(PLACES)]
    else:                                # the cat that sees the dogs is happy .
        obj, _ = noun_phrase(rng)
        words = subj + ["that", verb(rng, pl)] + obj + [be, rng.choice(ADJS)]
    return " ".join(words + ["."])


def make_corpus(n_sentences=4000, seed=0):
    rng = random.Random(seed)
    return "\n".join(sentence(rng) for _ in range(n_sentences))


def agreement_prompts(n=200, seed=123):
    """Prompts that stop right before is/are, with the correct answer.

    Only 'mismatch' cases: subject and object differ in number, so the nearest
    noun points to the wrong verb form."""
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        subj, pl = noun_phrase(rng)
        obj, pl2 = noun_phrase(rng)
        if pl == pl2:
            continue
        words = subj + ["that", verb(rng, pl)] + obj
        out.append((" ".join(words), "are" if pl else "is"))
    return out


if __name__ == "__main__":
    text = make_corpus(10)
    print(text)
