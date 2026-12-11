"""vocab.py - the 'word dictionary': turns words into numbers and back.

.NET bridge: this is two Dictionary<string,int> / List<string> lookups.
    stoi  = string -> int   (like Dictionary<string,int>)
    itos  = int -> string   (like List<string>, index = id)
"""
from collections import Counter

PAD, UNK, BOS, EOS = "<pad>", "<unk>", "<bos>", "<eos>"
SPECIALS = [PAD, UNK, BOS, EOS]


def tokenize(text):
    """Split text into word tokens. Lower-case, '.' becomes its own token.
    'The cat sat.' -> ['the', 'cat', 'sat', '.']"""
    text = text.lower().replace(".", " . ").replace(",", " , ")
    return text.split()


class WordVocab:
    def __init__(self, texts, min_freq=1):
        counts = Counter(tok for t in texts for tok in tokenize(t))
        # most frequent first; ties broken alphabetically so ids are stable
        words = sorted((w for w, c in counts.items() if c >= min_freq),
                       key=lambda w: (-counts[w], w))
        self.itos = SPECIALS + [w for w in words if w not in SPECIALS]
        self.stoi = {w: i for i, w in enumerate(self.itos)}
        self.counts = counts

    def __len__(self):
        return len(self.itos)

    def encode(self, text, add_bos=False, add_eos=False):
        ids = [self.stoi.get(tok, self.stoi[UNK]) for tok in tokenize(text)]
        if add_bos:
            ids = [self.stoi[BOS]] + ids
        if add_eos:
            ids = ids + [self.stoi[EOS]]
        return ids

    def decode(self, ids, skip_special=True):
        words = [self.itos[i] for i in ids]
        if skip_special:
            words = [w for w in words if w not in (PAD, BOS, EOS)]
        return " ".join(words).replace(" .", ".")
