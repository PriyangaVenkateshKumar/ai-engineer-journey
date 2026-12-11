"""bigram.py - the baseline: predict the next word from ONLY the previous word.

It's a big counting table: counts[prev][next]. No learning, no attention.
If our transformer can't beat this, it learned nothing useful.
"""
import numpy as np


class BigramModel:
    def __init__(self, vocab_size):
        self.counts = np.ones((vocab_size, vocab_size))   # +1 smoothing: never probability 0

    def fit(self, ids):
        for a, b in zip(ids[:-1], ids[1:]):
            self.counts[a, b] += 1
        return self

    def probs(self, prev_id):
        row = self.counts[prev_id]
        return row / row.sum()

    def loss(self, ids):
        """Average cross-entropy (in nats) of predicting ids[1:] from ids[:-1]."""
        return float(-np.mean([np.log(self.probs(a)[b]) for a, b in zip(ids[:-1], ids[1:])]))
