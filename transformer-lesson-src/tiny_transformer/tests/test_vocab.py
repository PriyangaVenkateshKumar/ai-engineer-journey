from vocab import WordVocab, tokenize, UNK


def test_tokenize_splits_full_stop():
    assert tokenize("The cat sat.") == ["the", "cat", "sat", "."]


def test_specials_come_first_then_by_frequency():
    v = WordVocab(["b a a . a b c"])
    assert v.itos[:4] == ["<pad>", "<unk>", "<bos>", "<eos>"]
    assert v.itos[4:] == ["a", "b", ".", "c"]   # a=3, b=2, then ties alphabetical


def test_round_trip_and_unknown():
    v = WordVocab(["the cat sat on the mat ."])
    ids = v.encode("the cat sat on the mat.")
    assert v.decode(ids) == "the cat sat on the mat."
    assert v.encode("the zebra")[1] == v.stoi[UNK]


def test_bos_eos():
    v = WordVocab(["hi there"])
    ids = v.encode("hi", add_bos=True, add_eos=True)
    assert ids[0] == v.stoi["<bos>"] and ids[-1] == v.stoi["<eos>"]
    assert v.decode(ids) == "hi"
