"""train_numpy.py - train the NumPy TinyGPT on the synthetic corpus.

Run:  python train_numpy.py            (about 2-4 minutes on a laptop CPU)
      python train_numpy.py --steps 300  (quick smoke run)
"""
import argparse, json, math, time
import numpy as np
from data import make_corpus, agreement_prompts
from vocab import WordVocab
from model_numpy import TinyGPT, Adam, softmax
from bigram import BigramModel


def get_batch(data, block, batch, rng):
    """Pick `batch` random windows. y is x shifted left by one: the next word."""
    ix = rng.integers(0, len(data) - block - 1, batch)
    x = np.stack([data[i:i + block] for i in ix])
    y = np.stack([data[i + 1:i + block + 1] for i in ix])
    return x, y


def evaluate(model, data, block, rng, n_batches=20, batch=64):
    return float(np.mean([model.forward(*get_batch(data, block, batch, rng))[1] for _ in range(n_batches)]))


def agreement_accuracy(model, vocab, prompts):
    """For 'the cat that sees the dogs' does the model prefer 'is' over 'are'?"""
    is_id, are_id = vocab.stoi["is"], vocab.stoi["are"]
    right = 0
    for text, answer in prompts:
        ids = vocab.encode(". " + text)[-model.T:]
        logits, _ = model.forward(np.array([ids]))
        pick = "is" if logits[0, -1, is_id] > logits[0, -1, are_id] else "are"
        right += pick == answer
    return right / len(prompts)


def bigram_agreement(bigram, vocab, prompts):
    right = 0
    for text, answer in prompts:
        p = bigram.probs(vocab.encode(text)[-1])
        pick = "is" if p[vocab.stoi["is"]] > p[vocab.stoi["are"]] else "are"
        right += pick == answer
    return right / len(prompts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=2000)
    ap.add_argument("--block", type=int, default=16)
    ap.add_argument("--d_model", type=int, default=32)
    ap.add_argument("--heads", type=int, default=2)
    ap.add_argument("--layers", type=int, default=2)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--save", default="tiny_gpt.npz")
    args = ap.parse_args()

    text = make_corpus(4000, seed=0)
    vocab = WordVocab([text])
    ids = np.array(vocab.encode(text), dtype=np.int64)
    n = int(0.9 * len(ids))
    train, val = ids[:n], ids[n:]
    print(f"corpus: {len(ids):,} tokens | vocab: {len(vocab)} words | train {len(train):,} / val {len(val):,}")

    bigram = BigramModel(len(vocab)).fit(train)
    prompts = agreement_prompts(200)
    print(f"bigram baseline: val loss {bigram.loss(val):.3f} | is/are accuracy {bigram_agreement(bigram, vocab, prompts):.0%}")

    model = TinyGPT(len(vocab), args.block, args.d_model, args.heads, args.layers, seed=args.seed)
    print(f"TinyGPT parameters: {model.n_params():,}")
    rng = np.random.default_rng(args.seed)
    opt = Adam(model.p, lr=args.lr)
    print(f"loss before training should be about ln({len(vocab)}) = {math.log(len(vocab)):.3f}")
    history, t0 = [], time.time()
    for step in range(args.steps + 1):
        lr = args.lr * 0.5 * (1 + math.cos(math.pi * step / args.steps))   # cosine decay
        opt.lr = lr
        x, y = get_batch(train, args.block, args.batch, rng)
        _, loss = model.forward(x, y)
        if step % 100 == 0:
            vl = evaluate(model, val, args.block, rng)
            history.append({"step": step, "train": round(loss, 4), "val": round(vl, 4)})
            print(f"step {step:5d} | train {loss:.3f} | val {vl:.3f} | {time.time()-t0:5.1f}s")
        if step == args.steps:
            break
        grads = model.backward()
        opt.step(grads)

    acc = agreement_accuracy(model, vocab, prompts)
    print(f"TinyGPT is/are accuracy on tricky sentences: {acc:.0%}")
    gen = np.random.default_rng(1)
    start = vocab.encode(".")
    for i in range(5):
        out = model.generate(start, 24, temperature=0.8, rng=gen)
        print("sample:", vocab.decode(out[1:]).split("\n")[0])
    np.savez(args.save, **model.p)
    with open("history.json", "w") as f:
        json.dump(history, f)
    print("saved", args.save, "and history.json")


if __name__ == "__main__":
    main()
