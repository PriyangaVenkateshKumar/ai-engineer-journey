"""model_torch.py - the SAME TinyGPT, now in PyTorch (optional, step 2).

Everything you wrote by hand in model_numpy.py has a one-line PyTorch twin:
    tok_emb[ids]           -> nn.Embedding
    layernorm_fwd/bwd      -> nn.LayerNorm
    h @ W + b              -> nn.Linear
    backward()             -> loss.backward()   (autograd writes it for you)
    Adam class             -> torch.optim.AdamW

Run:  python model_torch.py                 (CPU is fine; Colab GPU is faster)
      python model_torch.py --d_model 64 --layers 4 --steps 3000   (bigger)
"""
import argparse, math, time
import torch
import torch.nn as nn
import torch.nn.functional as F
from data import make_corpus, agreement_prompts
from vocab import WordVocab


class CausalSelfAttention(nn.Module):
    def __init__(self, C, H, T):
        super().__init__()
        self.H = H
        self.qkv = nn.Linear(C, 3 * C, bias=False)    # Wq, Wk, Wv glued into one matrix
        self.proj = nn.Linear(C, C)                    # Wo, bo
        self.register_buffer("mask", torch.tril(torch.ones(T, T, dtype=torch.bool)))

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.qkv(x).split(C, dim=2)
        q, k, v = (m.view(B, T, self.H, C // self.H).transpose(1, 2) for m in (q, k, v))
        att = (q @ k.transpose(-2, -1)) / math.sqrt(C // self.H)
        att = att.masked_fill(~self.mask[:T, :T], float("-inf")).softmax(-1)
        self.last_attn = att.detach()
        y = (att @ v).transpose(1, 2).reshape(B, T, C)
        # in real code: y = F.scaled_dot_product_attention(q, k, v, is_causal=True)  (FlashAttention)
        return self.proj(y)


class Block(nn.Module):
    def __init__(self, C, H, T):
        super().__init__()
        self.ln1, self.attn = nn.LayerNorm(C), CausalSelfAttention(C, H, T)
        self.ln2 = nn.LayerNorm(C)
        self.ffn = nn.Sequential(nn.Linear(C, 4 * C), nn.GELU(), nn.Linear(4 * C, C))

    def forward(self, x):
        x = x + self.attn(self.ln1(x))     # residual 1
        x = x + self.ffn(self.ln2(x))      # residual 2
        return x


class TinyGPT(nn.Module):
    def __init__(self, V, T=16, C=32, H=2, L=2):
        super().__init__()
        self.T = T
        self.tok_emb, self.pos_emb = nn.Embedding(V, C), nn.Embedding(T, C)
        self.blocks = nn.Sequential(*[Block(C, H, T) for _ in range(L)])
        self.lnf, self.head = nn.LayerNorm(C), nn.Linear(C, V, bias=False)
        self.apply(self._init)

    @staticmethod
    def _init(m):
        if isinstance(m, (nn.Linear, nn.Embedding)):
            nn.init.normal_(m.weight, 0.0, 0.02)
        if isinstance(m, nn.Linear) and m.bias is not None:
            nn.init.zeros_(m.bias)

    def forward(self, ids, targets=None):
        B, T = ids.shape
        x = self.tok_emb(ids) + self.pos_emb(torch.arange(T, device=ids.device))
        logits = self.head(self.lnf(self.blocks(x)))
        loss = None if targets is None else F.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1))
        return logits, loss

    @torch.no_grad()
    def generate(self, ids, n_new, temperature=1.0, top_k=None):
        for _ in range(n_new):
            logits, _ = self(ids[:, -self.T:])
            z = logits[:, -1] / temperature
            if top_k:
                v, _ = torch.topk(z, top_k)
                z[z < v[:, [-1]]] = float("-inf")
            ids = torch.cat([ids, torch.multinomial(z.softmax(-1), 1)], dim=1)
        return ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=2000)
    ap.add_argument("--block", type=int, default=16)
    ap.add_argument("--d_model", type=int, default=32)
    ap.add_argument("--heads", type=int, default=2)
    ap.add_argument("--layers", type=int, default=2)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=3e-3)
    args = ap.parse_args()
    torch.manual_seed(0)
    dev = "cuda" if torch.cuda.is_available() else "cpu"

    text = make_corpus(4000, seed=0)
    vocab = WordVocab([text])
    data = torch.tensor(vocab.encode(text), dtype=torch.long)
    n = int(0.9 * len(data))
    train, val = data[:n], data[n:]

    def batch(split):
        d = train if split == "train" else val
        ix = torch.randint(len(d) - args.block - 1, (args.batch,))
        x = torch.stack([d[i:i + args.block] for i in ix])
        y = torch.stack([d[i + 1:i + args.block + 1] for i in ix])
        return x.to(dev), y.to(dev)

    model = TinyGPT(len(vocab), args.block, args.d_model, args.heads, args.layers).to(dev)
    print(f"device {dev} | parameters {sum(p.numel() for p in model.parameters()):,}")
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, args.steps)
    t0 = time.time()
    for step in range(args.steps + 1):
        if step % 200 == 0:
            model.eval()
            with torch.no_grad():
                vl = sum(model(*batch("val"))[1].item() for _ in range(20)) / 20
            model.train()
            print(f"step {step:5d} | val {vl:.3f} | {time.time()-t0:5.1f}s")
        if step == args.steps:
            break
        _, loss = model(*batch("train"))
        opt.zero_grad(set_to_none=True)
        loss.backward()                    # autograd = the backward() you wrote by hand
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step(); sched.step()

    model.eval()
    right = 0
    prompts = agreement_prompts(200)
    for text_, ans in prompts:
        ids = torch.tensor([vocab.encode(". " + text_)], device=dev)
        z = model(ids)[0][0, -1]
        right += ("is" if z[vocab.stoi["is"]] > z[vocab.stoi["are"]] else "are") == ans
    print(f"is/are accuracy on tricky sentences: {right / len(prompts):.0%}")
    start = torch.tensor([vocab.encode(".")], device=dev)
    for _ in range(3):
        print("sample:", vocab.decode(model.generate(start, 24, 0.8)[0, 1:].tolist()))
    torch.save(model.state_dict(), "tiny_gpt_torch.pt")


if __name__ == "__main__":
    main()
