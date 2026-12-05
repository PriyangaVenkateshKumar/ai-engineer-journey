"""Split a long document into overlapping chunks that each fit a token budget.

Day 1 concept. Think of pagination for an API: you can't return 1M rows in one
response, so you page. Chunking is pagination for a model's attention.

Strategy (simple and robust):
1. Split into paragraphs (blank lines), so we cut where the author paused.
2. If one paragraph is too big on its own, split it into sentences.
3. Greedily pack pieces into a chunk until the next one would overflow.
4. Start the next chunk with the last ~overlap tokens of the previous one,
   so an idea that straddles the boundary isn't cut in half.
"""

import re
from dataclasses import dataclass

from briefme.tokens import Encoder, count_tokens, get_encoder


@dataclass
class Chunk:
    index: int   # position in the document (0, 1, 2, ...)
    text: str
    tokens: int


def split_paragraphs(text: str) -> list[str]:
    # \n\s*\n = a blank line (possibly with spaces). strip() drops empty bits.
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def split_sentences(paragraph: str) -> list[str]:
    # Split after . ! or ? followed by whitespace. Not perfect (e.g. "Dr. Smith"), but cheap.
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", paragraph) if s.strip()]


def _pieces(text: str, max_tokens: int, encode: Encoder) -> list[str]:
    """Paragraphs, with any oversized paragraph broken into sentences (and hard-cut if needed)."""
    out: list[str] = []
    for para in split_paragraphs(text):
        if count_tokens(para, encode) <= max_tokens:
            out.append(para)
            continue
        for sent in split_sentences(para):
            if count_tokens(sent, encode) <= max_tokens:
                out.append(sent)
            else:  # a monster sentence: cut by characters (≈ 4 chars per token)
                step = max_tokens * 4
                out.extend(sent[i : i + step] for i in range(0, len(sent), step))
    return out


def _tail(pieces: list[str], overlap_tokens: int, encode: Encoder) -> list[str]:
    """The last few pieces whose total size is <= overlap_tokens (the overlap carry-over)."""
    tail: list[str] = []
    total = 0
    for piece in reversed(pieces):
        n = count_tokens(piece, encode)
        if total + n > overlap_tokens:
            break
        tail.insert(0, piece)
        total += n
    return tail


def chunk_text(
    text: str,
    max_tokens: int = 3_000,
    overlap_tokens: int = 150,
    encode: Encoder | None = None,
) -> list[Chunk]:
    """Return chunks of at most ~max_tokens each, overlapping by up to overlap_tokens."""
    if max_tokens <= 0:
        raise ValueError("max_tokens must be positive")
    if overlap_tokens >= max_tokens:
        raise ValueError("overlap_tokens must be smaller than max_tokens")
    encode = encode or get_encoder()

    chunks: list[Chunk] = []
    current: list[str] = []

    def flush():
        body = "\n\n".join(current)
        chunks.append(Chunk(index=len(chunks), text=body, tokens=count_tokens(body, encode)))

    for piece in _pieces(text, max_tokens, encode):
        candidate = "\n\n".join(current + [piece])
        if current and count_tokens(candidate, encode) > max_tokens:
            flush()
            # Carry the tail over, unless the tail plus this piece would overflow again.
            carry = _tail(current, overlap_tokens, encode)
            if count_tokens("\n\n".join(carry + [piece]), encode) > max_tokens:
                carry = []
            current = carry
        current.append(piece)
    if current:
        flush()
    return chunks
