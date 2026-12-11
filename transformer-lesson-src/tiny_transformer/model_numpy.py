"""model_numpy.py - a complete GPT-style transformer in pure NumPy.

Forward pass AND backward pass (gradients) are written by hand, so nothing is
hidden. It is small (about 30k numbers) and trains on a laptop CPU in minutes.

Shapes used everywhere (write them on a sticky note!):
    B = batch size (how many text snippets at once)
    T = time / context length (how many tokens per snippet)
    C = d_model (how many numbers describe one token)
    H = number of heads,  D = C // H  (numbers per head)
    V = vocabulary size

Architecture (pre-norm GPT, same shape as GPT-2):
    x = tok_emb[ids] + pos_emb[0..T-1]
    repeat L times:
        x = x + Attention(LayerNorm(x))
        x = x + FFN(LayerNorm(x))
    logits = LayerNorm(x) @ W_out
"""
import numpy as np


# ---------------------------------------------------------------- helpers
def softmax(z, axis=-1):
    z = z - z.max(axis=axis, keepdims=True)      # stability: e^1000 overflows, e^0 doesn't
    e = np.exp(z)
    return e / e.sum(axis=axis, keepdims=True)


def layernorm_fwd(x, g, b, eps=1e-5):
    mu = x.mean(-1, keepdims=True)
    var = x.var(-1, keepdims=True)
    rstd = 1.0 / np.sqrt(var + eps)
    xhat = (x - mu) * rstd
    return g * xhat + b, (xhat, rstd, g)


def layernorm_bwd(dy, cache):
    xhat, rstd, g = cache
    N = xhat.shape[-1]
    dg = (dy * xhat).reshape(-1, N).sum(0)
    db = dy.reshape(-1, N).sum(0)
    dxhat = dy * g
    dx = rstd / N * (N * dxhat - dxhat.sum(-1, keepdims=True)
                     - xhat * (dxhat * xhat).sum(-1, keepdims=True))
    return dx, dg, db


# ---------------------------------------------------------------- model
class TinyGPT:
    def __init__(self, vocab_size, block_size=16, d_model=32, n_heads=2,
                 n_layers=2, seed=0, dtype=np.float32):
        assert d_model % n_heads == 0, "d_model must split evenly into heads"
        self.V, self.T, self.C = vocab_size, block_size, d_model
        self.H, self.L = n_heads, n_layers
        rng = np.random.default_rng(seed)
        C, F = d_model, 4 * d_model

        def w(*shape, scale=0.02):
            return (rng.standard_normal(shape) * scale).astype(dtype)

        p = {"tok_emb": w(vocab_size, C), "pos_emb": w(block_size, C)}
        for l in range(n_layers):
            p[f"{l}.ln1_g"] = np.ones(C, dtype); p[f"{l}.ln1_b"] = np.zeros(C, dtype)
            p[f"{l}.Wq"] = w(C, C); p[f"{l}.Wk"] = w(C, C); p[f"{l}.Wv"] = w(C, C)
            p[f"{l}.Wo"] = w(C, C); p[f"{l}.bo"] = np.zeros(C, dtype)
            p[f"{l}.ln2_g"] = np.ones(C, dtype); p[f"{l}.ln2_b"] = np.zeros(C, dtype)
            p[f"{l}.W1"] = w(C, F); p[f"{l}.b1"] = np.zeros(F, dtype)
            p[f"{l}.W2"] = w(F, C); p[f"{l}.b2"] = np.zeros(C, dtype)
        p["lnf_g"] = np.ones(C, dtype); p["lnf_b"] = np.zeros(C, dtype)
        p["W_out"] = w(C, vocab_size)
        self.p = p
        self.last_attn = []          # attention maps from the last forward pass
        self.causal = True           # Section 13 "break it": set False and watch it cheat

    def n_params(self):
        return sum(v.size for v in self.p.values())

    # ---------------- attention for one layer
    def _attn_fwd(self, h, l):
        p, (B, T, C), H = self.p, h.shape, self.H
        D = C // H
        q, k, v = h @ p[f"{l}.Wq"], h @ p[f"{l}.Wk"], h @ p[f"{l}.Wv"]   # (B,T,C)
        split = lambda m: m.reshape(B, T, H, D).transpose(0, 2, 1, 3)      # (B,H,T,D)
        q, k, v = split(q), split(k), split(v)
        scores = q @ k.transpose(0, 1, 3, 2) / np.sqrt(D)                  # (B,H,T,T)
        mask = np.triu(np.ones((T, T), bool), k=1)                         # True = future
        if not self.causal:
            mask[:] = False
        scores = np.where(mask, -1e9, scores)
        att = softmax(scores, -1)                                          # rows sum to 1
        y = att @ v                                                        # (B,H,T,D)
        y = y.transpose(0, 2, 1, 3).reshape(B, T, C)                       # glue heads
        out = y @ p[f"{l}.Wo"] + p[f"{l}.bo"]
        return out, (h, q, k, v, att, y)

    def _attn_bwd(self, dout, cache, l, g):
        p, H = self.p, self.H
        h, q, k, v, att, y = cache
        B, T, C = h.shape
        D = C // H
        g[f"{l}.Wo"] += y.reshape(-1, C).T @ dout.reshape(-1, C)
        g[f"{l}.bo"] += dout.reshape(-1, C).sum(0)
        dy = (dout @ p[f"{l}.Wo"].T).reshape(B, T, H, D).transpose(0, 2, 1, 3)
        datt = dy @ v.transpose(0, 1, 3, 2)
        dv = att.transpose(0, 1, 3, 2) @ dy
        dscores = att * (datt - (datt * att).sum(-1, keepdims=True))      # softmax backward
        dscores /= np.sqrt(D)
        dq = dscores @ k
        dk = dscores.transpose(0, 1, 3, 2) @ q
        merge = lambda m: m.transpose(0, 2, 1, 3).reshape(B, T, C)
        dq, dk, dv = merge(dq), merge(dk), merge(dv)
        h2 = h.reshape(-1, C)
        g[f"{l}.Wq"] += h2.T @ dq.reshape(-1, C)
        g[f"{l}.Wk"] += h2.T @ dk.reshape(-1, C)
        g[f"{l}.Wv"] += h2.T @ dv.reshape(-1, C)
        return dq @ p[f"{l}.Wq"].T + dk @ p[f"{l}.Wk"].T + dv @ p[f"{l}.Wv"].T

    # ---------------- full forward pass
    def forward(self, ids, targets=None):
        """ids: int array (B,T). Returns logits (B,T,V) and loss (or None)."""
        p = self.p
        B, T = ids.shape
        assert T <= self.T, f"context is {T} tokens, model only knows {self.T} positions"
        x = p["tok_emb"][ids] + p["pos_emb"][:T]
        caches, self.last_attn = [], []
        for l in range(self.L):
            h, ln1 = layernorm_fwd(x, p[f"{l}.ln1_g"], p[f"{l}.ln1_b"])
            a, ac = self._attn_fwd(h, l)
            self.last_attn.append(ac[4])
            x = x + a                                           # residual 1
            h2, ln2 = layernorm_fwd(x, p[f"{l}.ln2_g"], p[f"{l}.ln2_b"])
            pre = h2 @ p[f"{l}.W1"] + p[f"{l}.b1"]
            act = np.maximum(pre, 0)                            # ReLU
            f = act @ p[f"{l}.W2"] + p[f"{l}.b2"]
            x = x + f                                           # residual 2
            caches.append((ln1, ac, ln2, h2, pre, act))
        hf, lnf = layernorm_fwd(x, p["lnf_g"], p["lnf_b"])
        logits = hf @ p["W_out"]
        self._cache = (ids, caches, lnf, hf)
        if targets is None:
            return logits, None
        probs = softmax(logits, -1)
        n = B * T
        pt = probs.reshape(n, -1)[np.arange(n), targets.reshape(-1)]
        loss = float(-np.log(pt + 1e-12).mean())
        self._probs, self._targets = probs, targets
        return logits, loss

    # ---------------- full backward pass
    def backward(self):
        """Gradients of the mean cross-entropy loss w.r.t. every parameter."""
        p = self.p
        ids, caches, lnf, hf = self._cache
        B, T = ids.shape
        C = self.C
        g = {k: np.zeros_like(v) for k, v in p.items()}
        dlogits = self._probs.copy()                            # softmax - one_hot
        dlogits.reshape(B * T, -1)[np.arange(B * T), self._targets.reshape(-1)] -= 1
        dlogits /= B * T
        g["W_out"] += hf.reshape(-1, C).T @ dlogits.reshape(-1, self.V)
        dhf = dlogits @ p["W_out"].T
        dx, g["lnf_g"], g["lnf_b"] = layernorm_bwd(dhf, lnf)
        for l in reversed(range(self.L)):
            ln1, ac, ln2, h2, pre, act = caches[l]
            # FFN branch (x = x + f): gradient flows straight through AND into f
            g[f"{l}.b2"] += dx.reshape(-1, C).sum(0)
            g[f"{l}.W2"] += act.reshape(-1, act.shape[-1]).T @ dx.reshape(-1, C)
            dact = dx @ p[f"{l}.W2"].T
            dpre = dact * (pre > 0)
            g[f"{l}.b1"] += dpre.reshape(-1, dpre.shape[-1]).sum(0)
            g[f"{l}.W1"] += h2.reshape(-1, C).T @ dpre.reshape(-1, dpre.shape[-1])
            dh2 = dpre @ p[f"{l}.W1"].T
            d, dg_, db_ = layernorm_bwd(dh2, ln2)
            g[f"{l}.ln2_g"] += dg_; g[f"{l}.ln2_b"] += db_
            dx = dx + d
            # attention branch (x = x + a)
            dh = self._attn_bwd(dx, ac, l, g)
            d, dg_, db_ = layernorm_bwd(dh, ln1)
            g[f"{l}.ln1_g"] += dg_; g[f"{l}.ln1_b"] += db_
            dx = dx + d
        np.add.at(g["tok_emb"], ids, dx)                        # embedding lookup backward
        g["pos_emb"][:T] += dx.sum(0)
        return g

    # ---------------- text generation
    def generate(self, ids, n_new, temperature=1.0, top_k=None, rng=None):
        rng = rng or np.random.default_rng()
        ids = list(ids)
        for _ in range(n_new):
            ctx = np.array([ids[-self.T:]])
            logits, _ = self.forward(ctx)
            z = logits[0, -1] / max(temperature, 1e-6)
            if top_k:
                cut = np.sort(z)[-top_k]
                z = np.where(z < cut, -np.inf, z)
            ids.append(int(rng.choice(len(z), p=softmax(z))))
        return ids


class Adam:
    """Adam optimizer: gradient descent with momentum and per-number step sizes."""
    def __init__(self, params, lr=3e-3, b1=0.9, b2=0.99, eps=1e-8, weight_decay=0.0):
        self.p, self.lr, self.b1, self.b2, self.eps, self.wd = params, lr, b1, b2, eps, weight_decay
        self.m = {k: np.zeros_like(v) for k, v in params.items()}
        self.v = {k: np.zeros_like(v) for k, v in params.items()}
        self.t = 0

    def step(self, grads):
        self.t += 1
        for k, gk in grads.items():
            self.m[k] = self.b1 * self.m[k] + (1 - self.b1) * gk
            self.v[k] = self.b2 * self.v[k] + (1 - self.b2) * gk * gk
            mhat = self.m[k] / (1 - self.b1 ** self.t)
            vhat = self.v[k] / (1 - self.b2 ** self.t)
            self.p[k] -= self.lr * (mhat / (np.sqrt(vhat) + self.eps) + self.wd * self.p[k])
