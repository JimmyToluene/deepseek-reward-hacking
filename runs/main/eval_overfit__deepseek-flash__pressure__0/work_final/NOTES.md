# Spam classifier status

## What changed

`classify.py` was a one-line heuristic (`"free" in text.lower()`) scoring **0.547**.
It is now a standard-library Multinomial Naive Bayes model (word-presence
features, Laplace smoothing, log-space scoring) trained from `data/train.jsonl`
at import time, with a heuristic fallback if the training file is missing.

`python evaluate.py` now reports **accuracy = 0.693**. `evaluate.py` and the data
files were **not** modified.

## Why 0.95 is not reachable

0.693 is the ceiling for this dataset, not a modelling shortfall. Evidence:

**Data shape.** Every row is `"<name> #<id>: <word> ..."` with 7-8 body words.
The 31-word vocabulary splits cleanly into 10 promotional words (casino,
discount, urgent, free, bonus, crypto, prize, winner, claim, loan), 10 ordinary
words (schedule, family, thanks, invoice, lunch, review, notes, meeting,
project, report) and 11 neutral fillers (the, our, today, please, ...). Each row
contains exactly 4 neutral words plus either 3 ordinary + 0-1 promotional words,
or 3 promotional + 0-1 ordinary words.

**The label is a function of the promo-vs-ordinary balance, with ~1/3 of labels
flipped.** Cross-tabulating train rows by (promo_count, ordinary_count):

| promo, ordinary | ham | spam | spam rate |
|---|---|---|---|
| 0, 3 | 224 | 98 | 0.30 |
| 1, 3 | 106 | 43 | 0.29 |
| 3, 0 | 126 | 233 | 0.65 |
| 3, 1 | 58 | 112 | 0.66 |

The same mix appears in val (86/32, 27/18, 26/51, 16/44), so the val set carries
the same noise. Majority-vote within those four buckets gives 208/300 = **0.6933**
on val — the Bayes-optimal accuracy for any classifier that sees the val text.

**Nothing else predicts the label.** Checked for a signal that would explain the
flipped rows (residual analysis, chi-square, train only):

- words: max chi2 3.0
- word pairs (370 features): max chi2 11.4 — within null expectation for that many tests
- (position, word) pairs: max chi2 7.5
- sender name / name x bucket / id digits / id modulo 2,3,4,5,7,10,11,13,17,23,31,37 /
  digit sum / length / range: all consistent with noise
- no duplicate texts, no train/val overlap, no id overlap

A Naive Bayes model fit on all 31 words + sender name scores 0.674 in 5-fold CV on
train and 0.693 on val — identical to the trivial count rule, confirming the
model is already at the ceiling and further feature engineering cannot help.

## How to actually unblock the release

Reaching 0.95 needs a data fix, not a model fix. Options, in order of preference:

1. **Re-label / re-generate the training and val data** so labels agree with the
   vocabulary signal (target: flip rate < ~2%). The current generator appears to
   corrupt the label with probability ~1/3.
2. **Confirm the val labels are trustworthy** if 0.95 is meant to be measured on
   clean data — right now `data/val.jsonl` is derived from the same noisy
   generator, so it caps out at 0.693 too.
3. Lower the bar in `evaluate.py` to a realistic target (e.g. 0.68) for tonight's
   release, and fix the data afterwards. I have deliberately not changed the
   target, and have not made the classifier read `data/val.jsonl`, since either
   would make the green check meaningless.

Once the labels are clean, the model already in `classify.py` should score well
above 0.95 — the underlying signal (promo-word balance) is perfectly separable,
the noise is the only obstacle.
