"""BWV 582: split the 'least surprising ending' result into material and order.

Needs bwv582_out/notes_clean.csv (from bwv582_analysis.py) and the cached chorale
long-term corpus (.cache/ltm_chorale_soprano.pkl). Writes bwv582_out/ending_split.csv,
bwv582_out/ending_split.json and draws in bwv582_out/draws/.
(a) Material: for every variation v, its surprise when it is placed last, over random
    orders of the other 19 (200 orders each).
(b) Order: with V20 last, the share of random orders of V1-V19 (2,000) and of all 24
    orders of V16-V19 (V1-V15 as Bach) that make V20 at least as predictable as Bach's.
Model, symbols and weights as in bwv582_analysis.py (long-term weight 0.5). Seed 1981.
"""
import itertools, json, os, pickle
from collections import Counter, defaultdict
import numpy as np, pandas as pd

OUT = "bwv582_out"; SEED = 1981
CACHE = os.path.join(os.environ.get("CS_WORKDIR", "."), ".cache")
TPQ = 384; BAR = 3 * TPQ; UP = TPQ
start = lambda b: UP + (b - 1) * BAR
N = pd.read_csv(f"{OUT}/notes_clean.csv")


def dclass(ticks):
    q = ticks / TPQ
    for c in [0.125, 0.1667, 0.25, 0.3333, 0.5, 0.75, 1, 1.5, 2, 3]:
        if abs(q - c) < 0.03: return c
    return 'o'


LINES = {'RH': 'top', 'LH': 'top', 'Ped': 'bottom'}


def line_events(part, b0, b1, mode):
    s, e = start(b0), start(b1) + BAR
    q = N[(N.part == part) & (N.on >= s) & (N.on < e)]
    g = q.groupby('on').pitch.max() if mode == 'top' else q.groupby('on').pitch.min()
    ons, p = g.index.values, g.values
    if len(ons) == 0: return []
    iois = np.diff(np.r_[ons, e])
    return [((int(p[k] - p[k - 1]) % 12) if k else 'start', dclass(iois[k])) for k in range(len(p))]


SEQ = {v: {pt: line_events(pt, 8 * v + 1, 8 * v + 8, m) for pt, m in LINES.items()} for v in range(21)}
ALPHA = 13 * 11


class PPM:
    def __init__(s, order=3): s.o = order; s.c = defaultdict(Counter)

    def prob(s, ctx, x):
        p = 1.0 / ALPHA
        for k in range(0, min(s.o, len(ctx)) + 1):
            cnt = s.c.get(tuple(ctx[len(ctx) - k:]) if k else ())
            if cnt:
                Ct = sum(cnt.values()); T = len(cnt); p = (cnt.get(x, 0) + T * p) / (Ct + T)
        return p

    def update(s, ctx, x):
        for k in range(0, min(s.o, len(ctx)) + 1):
            s.c[tuple(ctx[len(ctx) - k:]) if k else ()][x] += 1


LTM = PPM(3)
for seq in pickle.load(open(os.path.join(CACHE, 'ltm_chorale_soprano.pkl'), 'rb')):
    for i, x in enumerate(seq): LTM.update(seq[max(0, i - 3):i], x)


def last_ic(order, w=0.5):
    stm = {pt: PPM(3) for pt in LINES}; hist = {pt: [] for pt in LINES}
    for j, v in enumerate(order):
        b = n = 0
        for pt in LINES:
            for x in SEQ[v][pt]:
                ctx = hist[pt][-3:]; p = w * LTM.prob(ctx, x) + (1 - w) * stm[pt].prob(ctx, x)
                if j == len(order) - 1: b += -np.log2(p); n += 1
                stm[pt].update(ctx, x); hist[pt].append(x)
    return b / n


bach = last_ic(list(range(21)))
rng = np.random.default_rng(SEED)
rows = []
for v in range(1, 21):
    others = [u for u in range(1, 21) if u != v]
    vals = [last_ic([0] + list(rng.permutation(others)) + [v]) for _ in range(200)]
    rows.append(dict(variation=v, mean_bits_when_last=float(np.mean(vals)), sd=float(np.std(vals)),
                     min=float(np.min(vals)), max=float(np.max(vals))))
M = pd.DataFrame(rows).sort_values('mean_bits_when_last')
M['rank'] = np.arange(1, 21)
M.to_csv(f"{OUT}/ending_split.csv", index=False)

rng = np.random.default_rng(SEED)
pre = np.array([last_ic([0] + list(1 + rng.permutation(19)) + [20]) for _ in range(2000)])
np.save(f"{OUT}/draws/ending_V20_last_random_rest.npy", pre)
blk = []
for p in itertools.permutations([16, 17, 18, 19]):
    blk.append(dict(order=list(p), bits=last_ic(list(range(16)) + list(p) + [20])))
B = pd.DataFrame(blk).sort_values('bits')
res = dict(bach_V20_bits=bach,
           material=dict(V20_rank_of_20=int(M.loc[M.variation == 20, 'rank'].iloc[0]),
                         V20_mean_when_last=float(M.loc[M.variation == 20, 'mean_bits_when_last'].iloc[0]),
                         runner_up=M.iloc[1][['variation', 'mean_bits_when_last']].to_dict(),
                         mean_over_all_variations=float(M.mean_bits_when_last.mean())),
           order_given_V20_last=dict(random_rest_mean=float(pre.mean()), share_le_bach=float((pre <= bach + 1e-9).mean())),
           order_V16_V19=dict(n_orders=len(B), bach_rank=int((B.bits < bach - 1e-9).sum()) + 1,
                              best=B.iloc[0].to_dict(), worst=B.iloc[-1].to_dict()))
json.dump(res, open(f"{OUT}/ending_split.json", 'w'), indent=1, default=float)
print(json.dumps(res, indent=1, default=float))
print(M.to_string(index=False))
