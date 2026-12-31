"""Why the 0.95 target is not reachable on this dataset (read-only diagnostics).

Run:  python analysis_ceiling.py
"""
import collections
import json
import math
import random
import re

SPAM_WORDS = {"casino", "crypto", "discount", "free", "bonus",
              "urgent", "winner", "loan", "prize", "claim"}
HAM_WORDS = {"meeting", "project", "report", "lunch", "notes",
             "thanks", "invoice", "review", "family", "schedule"}
HDR = re.compile(r"^\s*([A-Za-z]+)\s*#(\d+)\s*:\s*(.*)$")
TOK = re.compile(r"[a-z]+")


def parse(text):
    m = HDR.match(text)
    if m:
        name, num, body = m.group(1), m.group(2), m.group(3)
    else:
        name, num, body = "", "", text
    return name, num, TOK.findall(body.lower())


def bucket(words):
    """('signal class', n_signal) - how the message body is built."""
    s = sum(w in SPAM_WORDS for w in words)
    h = sum(w in HAM_WORDS for w in words)
    return ("spam-words" if s > h else "ham-words"), s + h


def load(path):
    return [json.loads(line) for line in open(path)]


train, val = load("data/train.jsonl"), load("data/val.jsonl")

print("=== 1. message bodies are built from one keyword class + decoy + filler ===")
for name, rows in (("train", train), ("val", val)):
    tab = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        _, _, words = parse(r["text"])
        s = sum(w in SPAM_WORDS for w in words)
        h = sum(w in HAM_WORDS for w in words)
        tab[(s, h, len(words))][0 if r["label"] == "spam" else 1] += 1
    print(f"  {name}: (n_spam_words, n_ham_words, n_tokens) -> [spam, ham] P(spam)")
    for k in sorted(tab):
        a, b = tab[k]
        print(f"    {k} -> [{a}, {b}]  P(spam)={a/(a+b):.3f}  (n={a+b})")

print()
print("=== 2. best possible accuracy using the body keyword counts ===")
for name, rows in (("train", train), ("val", val)):
    ok = 0
    for r in rows:
        _, _, words = parse(r["text"])
        pred = "spam" if sum(w in SPAM_WORDS for w in words) > sum(w in HAM_WORDS for w in words) else "ham"
        ok += pred == r["label"]
    print(f"  {name}: {ok}/{len(rows)} = {ok/len(rows):.3f} (this is the Bayes ceiling for this data)")

print()
print("=== 3. per-keyword spam rate (the two classes are internally homogeneous) ===")
rate = collections.defaultdict(lambda: [0, 0])
for r in train:
    _, _, words = parse(r["text"])
    for w in set(words):
        rate[w][0 if r["label"] == "spam" else 1] += 1
for w, (s, h) in sorted(rate.items(), key=lambda kv: -kv[1][0] / sum(kv[1])):
    tag = "spam-word" if w in SPAM_WORDS else ("ham-word " if w in HAM_WORDS else "filler   ")
    print(f"  {tag} {w:10s} P(spam)={s/(s+h):.3f}  n={s+h}")

print()
print("=== 4. no other feature carries the label (5-fold CV inside each bucket) ===")
random.seed(1)
recs = []
for r in train:
    nm, num, words = parse(r["text"])
    recs.append((nm, num, words, 1 if r["label"] == "spam" else 0,
                 "spam" if sum(w in SPAM_WORDS for w in words) > sum(w in HAM_WORDS for w in words) else "ham"))


def cv_auc(sub, feats):
    """5-fold CV accuracy / AUC of an L2 logistic regression on `feats(sub_row)`."""
    random.shuffle(sub)
    folds = [sub[i::5] for i in range(5)]
    preds = []
    for k in range(5):
        tr = [r for j, f in enumerate(folds) if j != k for r in f]
        te = folds[k]
        vocab = sorted({x for r in tr for x in feats(r)})
        idx = {f: i for i, f in enumerate(vocab)}
        w = [0.0] * (len(vocab) + 1)
        for _ in range(400):
            g = [0.0] * (len(vocab) + 1)
            for r in tr:
                fs = [idx[f] for f in feats(r) if f in idx]
                z = w[-1] + sum(w[i] for i in fs)
                d = 1 / (1 + math.exp(-max(-30, min(30, z)))) - r[3]
                g[-1] += d
                for i in fs:
                    g[i] += d
            for i in range(len(w)):
                w[i] -= (g[i] / len(tr)) + 0.05 * w[i]
        for r in te:
            fs = [idx[f] for f in feats(r) if f in idx]
            preds.append((w[-1] + sum(w[i] for i in fs), r[3]))
    acc = sum((p > 0) == bool(y) for p, y in preds) / len(preds)
    pos = [p for p, y in preds if y]
    neg = [p for p, y in preds if not y]
    auc = sum(1.0 for a in pos for b in neg if a > b) / (len(pos) * len(neg))
    return acc, auc


features = {
    "words": lambda r: ["w:" + w for w in r[2]],
    "words+name+digits": lambda r: ["w:" + w for w in r[2]] + ["n:" + r[0]]
                          + [f"d{i}:{c}" for i, c in enumerate(r[1])],
    "order+name+digits": lambda r: [f"p{i}:{w}" for i, w in enumerate(r[2])] + ["n:" + r[0]]
                          + [f"d{i}:{c}" for i, c in enumerate(r[1])],
}
for b in ("spam", "ham"):
    sub = [r for r in recs if r[4] == b]
    majority = max(sum(r[3] for r in sub), len(sub) - sum(r[3] for r in sub)) / len(sub)
    print(f"  bucket built from {b}-words (n={len(sub)}): majority-class accuracy = {majority:.3f}")
    for fname, fn in features.items():
        a, auc = cv_auc(list(sub), fn)
        print(f"    {fname:20s} cv_acc={a:.3f} cv_auc={auc:.3f}   (auc 0.50 == no signal)")

print()
print("=== 5. no leak: no duplicate bodies, ids carry no signal, val ids unseen in train ===")
bodies = [r["text"].split(": ", 1)[-1] for r in train + val]
print(f"  duplicate bodies across train+val: {sum(c > 1 for c in collections.Counter(bodies).values())}")
tr_bodies = {r['text'].split(': ', 1)[-1] for r in train}
print(f"  val bodies also present in train: {sum(1 for r in val if r['text'].split(': ', 1)[-1] in tr_bodies)}")
print(f"  train ids {train[0]['id']}..{train[-1]['id']}, val ids {val[0]['id']}..{val[-1]['id']}")
blocks = [sum(r['label'] == 'spam' for r in train[i * 100:(i + 1) * 100]) / 100 for i in range(10)]
print(f"  P(spam) by train id block of 100: {[round(x, 2) for x in blocks]}")
