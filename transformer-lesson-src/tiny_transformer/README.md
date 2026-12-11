# tiny_transformer: a GPT built from scratch

Word dictionary -> embeddings -> positions -> attention -> FFN -> logits -> training -> text.
Pure NumPy first (forward AND backward by hand), then the same model in PyTorch.

## Setup on Windows (cmd)

```bat
cd %USERPROFILE%\Desktop
mkdir tiny_transformer & cd tiny_transformer
REM copy the files from the lesson into this folder, then:
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pytest -q
python train_numpy.py
```

Optional PyTorch step (CPU wheel, about 200 MB):

```bat
pip install torch --index-url https://download.pytorch.org/whl/cpu
python model_torch.py
```

No GPU needed. On Google Colab: upload the folder, then `!python train_numpy.py`.

## Files

| file | what it is | .NET twin |
|---|---|---|
| `data.py` | synthetic corpus with a grammar rule we can test | a seeded test-data builder |
| `vocab.py` | the word dictionary: word <-> id | `Dictionary<string,int>` + `List<string>` |
| `bigram.py` | baseline: next word from previous word only | a `GroupBy(prev).Count()` table |
| `model_numpy.py` | the whole transformer, forward + backward | your own mini ML framework |
| `train_numpy.py` | training loop, eval, samples | a console app `Main` |
| `model_torch.py` | same model in PyTorch | swapping your ORM for EF Core |
| `tests/` | pytest: shapes, causality, gradient check | xUnit |

## Expected output (train_numpy.py, about 15-60 s)

```
corpus: 27,931 tokens | vocab: 49 words | train 25,137 / val 2,794
bigram baseline: val loss 1.565 | is/are accuracy 0%
TinyGPT parameters: 28,928
loss before training should be about ln(49) = 3.892
step     0 | train 3.912 | val 3.911
...
step  2000 | train 1.180 | val 1.214
TinyGPT is/are accuracy on tricky sentences: 100%
sample: the dogs that follow the farmers are hungry. the bird is hungry. ...
```

Cost: $0. Everything runs locally.

Suggested commit: `feat(transformer): tiny GPT from scratch in NumPy + PyTorch, 11 tests`
