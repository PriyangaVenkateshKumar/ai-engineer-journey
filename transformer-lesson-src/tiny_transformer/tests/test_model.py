import math
import numpy as np
import pytest
from model_numpy import TinyGPT, softmax, layernorm_fwd


@pytest.fixture
def model():
    return TinyGPT(vocab_size=11, block_size=6, d_model=8, n_heads=2, n_layers=2, seed=1, dtype=np.float64)


def test_shapes(model):
    ids = np.zeros((3, 6), int)
    logits, loss = model.forward(ids)
    assert logits.shape == (3, 6, 11) and loss is None


def test_initial_loss_is_about_ln_vocab(model):
    rng = np.random.default_rng(0)
    _, loss = model.forward(rng.integers(0, 11, (4, 6)), rng.integers(0, 11, (4, 6)))
    assert abs(loss - math.log(11)) < 0.1      # untrained = uniform guess


def test_causal_no_peeking(model):
    """Changing a FUTURE token must not change predictions for earlier positions."""
    a = np.array([[1, 2, 3, 4, 5, 6]])
    b = a.copy(); b[0, 4] = 9
    la, _ = model.forward(a); lb, _ = model.forward(b)
    assert np.allclose(la[0, :4], lb[0, :4])
    assert not np.allclose(la[0, 4], lb[0, 4])


def test_attention_rows_sum_to_one(model):
    model.forward(np.array([[1, 2, 3]]))
    att = model.last_attn[0]
    assert np.allclose(att.sum(-1), 1.0)
    assert np.allclose(np.triu(att[0, 0], 1), 0)          # nothing above the diagonal


def test_layernorm_mean0_var1():
    x = np.array([[2.0, 4.0, 6.0, 8.0]])
    y, _ = layernorm_fwd(x, np.ones(4), np.zeros(4))
    assert abs(y.mean()) < 1e-9 and abs(y.var() - 1) < 1e-3


def test_softmax_is_stable():
    p = softmax(np.array([1000.0, 1001.0]))
    assert np.allclose(p, [0.26894142, 0.73105858])


def test_gradient_check(model):
    """Backward pass matches numerical slopes (finite differences)."""
    rng = np.random.default_rng(0)
    for k in model.p:
        model.p[k] = model.p[k] + rng.standard_normal(model.p[k].shape) * 0.3
    x, y = rng.integers(0, 11, (2, 6)), rng.integers(0, 11, (2, 6))
    model.forward(x, y); g = model.backward()
    for name in ["tok_emb", "pos_emb", "0.Wq", "0.Wk", "1.Wv", "1.W1", "1.ln2_g", "W_out"]:
        w = model.p[name]
        idx = tuple(rng.integers(0, s) for s in w.shape)
        old = w[idx]
        w[idx] = old + 1e-5; lp = model.forward(x, y)[1]
        w[idx] = old - 1e-5; lm = model.forward(x, y)[1]
        w[idx] = old
        num = (lp - lm) / 2e-5
        assert abs(num - g[name][idx]) < 1e-6 + 1e-4 * abs(num), name
