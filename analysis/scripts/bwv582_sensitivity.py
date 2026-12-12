"""BWV 582 — sensitivity analyses requested in review 02 (run after bwv582_analysis.py).

A. Bayesian comparison: (i) prior on boundary sets uniform over sets (main) vs uniform over the NUMBER of
   boundaries; (ii) original standardised features vs whitened principal components (>= 90% of variance),
   which removes the correlation that a product of per-feature likelihoods double-counts.
   Also: per-setting comparison of the single golden-section boundaries with "no boundaries".
B. Information content with a continuous line: the first note of a variation takes its interval from the
   previous variation's last note, and the last note's duration class is the time to the next onset
   across the boundary (main model: 'start' symbol and time to the variation's end).
C. Harmony with strict simultaneity (only notes sounding at the theme note; main: also notes starting
   within a sixteenth after it).
Outputs: bwv582_out/sens_*.csv and sens_summary.json. Seed 1981.
"""
import json, os, pickle
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.special import gammaln, logsumexp

OUT = 'bwv582_out'; SEED = 1981
TPQ = 384; BAR = 3 * TPQ; UP = TPQ
start = lambda b: UP + (b - 1) * BAR
CACHE = os.path.join(os.environ.get('CS_WORKDIR', '.'), '.cache')
R = {}

# ------------------------------------------------------------------ A. Bayesian comparison
Vm = pd.read_csv(f'{OUT}/variation_features.csv').set_index('var')
TEX = ['notes', 'onsets', 'min_ioi', 'poly', 'ped_frac', 'off8', 'trip', 'parts']
MAN = ['notes', 'onsets', 'min_ioi', 'poly', 'off8', 'trip']
REG = ['span', 'mean_pitch']
FEATSETS = {'all texture': TEX, 'manual texture only': MAN, 'texture + register': TEX + REG}


def prep(cols):
    Y = Vm.loc[1:20, cols].values; return (Y - Y.mean(0)) / Y.std(0, ddof=1)


def pca(Z, share=0.9):
    U, s, _ = np.linalg.svd(Z - Z.mean(0), full_matrices=False)
    k = int(np.searchsorted(np.cumsum(s ** 2) / (s ** 2).sum(), share) + 1)
    P = U[:, :k] * s[:k]; return (P - P.mean(0)) / P.std(0, ddof=1), k


def ml_reg(Z, X, k0, a0, b0):
    n = len(Z); V0i = k0 * np.eye(X.shape[1]); Vni = V0i + X.T @ X; Vn = np.linalg.inv(Vni)
    ld0 = np.linalg.slogdet(V0i)[1]; ldn = np.linalg.slogdet(Vni)[1]; an = a0 + n / 2; tot = 0
    for f in range(Z.shape[1]):
        y = Z[:, f]; mn = Vn @ X.T @ y; bn = b0 + 0.5 * (y @ y - mn @ Vni @ mn)
        tot += 0.5 * (ld0 - ldn) + a0 * np.log(b0) - an * np.log(bn) + gammaln(an) - gammaln(a0) - n / 2 * np.log(2 * np.pi)
    return tot


def all_sets_loglik(Z, k0, a0, b0):
    """Log marginal likelihood of every boundary set (bit c-2 set = a new segment starts at Vc)."""
    n, F = Z.shape; M = np.arange(2 ** (n - 1), dtype=np.int64)
    cur = np.zeros((len(M), F)); cnt = np.zeros(len(M)); q = np.zeros((len(M), F)); ld = np.zeros(len(M))
    for i in range(n):
        if i > 0:
            cut = ((M >> (i - 1)) & 1).astype(bool)
            q[cut] += cur[cut] ** 2 / (k0 + cnt[cut])[:, None]; ld[cut] += np.log(k0) - np.log(k0 + cnt[cut])
            cur[cut] = 0; cnt[cut] = 0
        cur += Z[i]; cnt += 1
    q += cur ** 2 / (k0 + cnt)[:, None]; ld += np.log(k0) - np.log(k0 + cnt)
    an = a0 + n / 2; bn = b0 + 0.5 * ((Z ** 2).sum(0)[None, :] - q)
    return (0.5 * ld[:, None] + a0 * np.log(b0) - an * np.log(bn) + gammaln(an) - gammaln(a0)
            - n / 2 * np.log(2 * np.pi)).sum(1)


POP = np.array([bin(m).count('1') for m in range(2 ** 19)])
mask = lambda s: sum(1 << (c - 2) for c in s)


def evidence(l, idx, prior):
    li = l[idx]
    if prior == 'uniform over sets': return logsumexp(li) - np.log(len(li))
    k = POP[idx]; parts = [logsumexp(li[k == j]) - np.log((k == j).sum()) for j in np.unique(k)]
    return logsumexp(parts) - np.log(len(parts))


def subsets(Sx):
    Sx = list(Sx); return [set(c) for r in range(len(Sx) + 1) for c in combinations(Sx, r)]


cb = [11, 14, 16]
MODELS = {
    'no blocks': [set()], 'golden, 13/21 only': [{13}], 'golden, 13th statement (V12) only': [{12}],
    'Alain: 7 groups of 3': [{3, 6, 9, 12, 15, 18}], 'golden, 8 and 13': [{13}, {8}, {8, 13}],
    'golden, nested (3,5,8,13,16,18)': [s for s in subsets({3, 5, 8, 13, 16, 18}) if s & {8, 13}],
    'halves/thirds': [{11}, {7}, {14}, {7, 14}],
    'simple ratios, nested': [s for s in subsets({5, 7, 10, 11, 14, 16}) if s & {7, 10, 11, 14}],
    'groups of five': [{6, 11, 16}],
    'regular groups (2-5)': [set(range(3, 21, 2)), {4, 7, 10, 13, 16, 19}, {5, 9, 13, 17}, {6, 11, 16}],
    'mirror-symmetric': [s | {22 - c for c in s} for s in subsets(range(2, 12))],
    'Wolff 1969 (2-3-4-2-4-3-2)': [{3, 6, 10, 12, 16, 19}],
    'Vogelsaenger 1972 (2-3-3-4-3-3-2)': [{3, 6, 9, 13, 16, 19}],
    'Stockmeier 1986 (13 groups)': [{3, 4, 5, 6, 9, 10, 12, 13, 16, 17, 18, 19}],
    'Radulescu 1980 (6 sections)': [{6, 10, 13, 16, 18}],
    'Williams 1996 (V12 / intermezzo / last two)': [{13, 16, 19}],
    'theme placement': [s for s in subsets(cb) if s], 'theme placement, all cuts': [set(cb)],
}
IDX = {m: np.array(sorted({mask(s) for s in sets})) for m, sets in MODELS.items()}
IDX['free segmentation'] = np.arange(2 ** 19)
XTREND = ((np.arange(1, 21) - 10.5) / 9.5)[:, None]

rows = []
for fname, cols in FEATSETS.items():
    for fmode in ['standardised features', 'principal components (90%)']:
        Z0 = prep(cols); Z, kpc = (Z0, len(cols)) if fmode.startswith('standard') else pca(Z0)
        for k0 in [0.1, 1.0, 10.0]:
            for ab in [0.5, 1.0, 2.0]:
                l = all_sets_loglik(Z, k0, ab, ab)
                lin = ml_reg(Z, np.c_[np.ones(20), XTREND], k0, ab, ab)
                for prior in ['uniform over sets', 'uniform over number of boundaries']:
                    ev = {m: evidence(l, ix, prior) for m, ix in IDX.items()}
                    ev['linear growth'] = lin
                    for m, v in ev.items():
                        rows.append(dict(features=fname, feature_mode=fmode, n_columns=kpc, prior=prior, k0=k0, ab=ab,
                                         model=m, lbf_vs_free=v - ev['free segmentation'], lbf_vs_none=v - ev['no blocks']))
G = pd.DataFrame(rows)
G['rank'] = G.groupby(['features', 'feature_mode', 'prior', 'k0', 'ab']).lbf_vs_free.rank(ascending=False)
G.to_csv(f'{OUT}/sens_bayes_grid.csv', index=False)
SB = G.groupby(['feature_mode', 'prior', 'model']).agg(median=('lbf_vs_free', 'median'), lo=('lbf_vs_free', 'min'),
                                                       hi=('lbf_vs_free', 'max'), times_best=('rank', lambda r: int((r == 1).sum())),
                                                       median_rank=('rank', 'median')).reset_index()
SB.to_csv(f'{OUT}/sens_bayes_summary.csv', index=False)
gold = {}
for (fm, pr), g in G.groupby(['feature_mode', 'prior']):
    for m in ['golden, 13/21 only', 'golden, 13th statement (V12) only']:
        x = g[g.model == m]
        gold[f'{fm} | {pr} | {m}'] = dict(below_no_blocks=int((x.lbf_vs_none < 0).sum()), of=len(x),
                                         below_free=int((x.lbf_vs_free < 0).sum()),
                                         median_vs_none=round(float(x.lbf_vs_none.median()), 2))
R['golden_vs_no_blocks'] = gold
top = SB.sort_values('median', ascending=False).groupby(['feature_mode', 'prior']).head(4)
R['top4'] = {f'{a} | {b}': list(zip(g.model, g['median'].round(2))) for (a, b), g in top.groupby(['feature_mode', 'prior'])}
print('A done'); print(json.dumps(R['golden_vs_no_blocks'], indent=1)); print(json.dumps(R['top4'], indent=1))

# ------------------------------------------------------------------ B. information content, continuous lines
N = pd.read_csv(f'{OUT}/notes_clean.csv')
LINES = {'RH': 'top', 'LH': 'top', 'Ped': 'bottom'}


def dclass(ticks):
    q = ticks / TPQ
    for c in [0.125, 0.1667, 0.25, 0.3333, 0.5, 0.75, 1, 1.5, 2, 3]:
        if abs(q - c) < 0.03: return c
    return 'o'


VAR = {}
for v in range(21):
    s0 = start(8 * v + 1)
    for pt, mode in LINES.items():
        q = N[(N.part == pt) & (N.on >= s0) & (N.on < s0 + 8 * BAR)]
        g = q.groupby('on').pitch.max() if mode == 'top' else q.groupby('on').pitch.min()
        VAR[(v, pt)] = (g.index.values - s0, g.values)

LTM_SEQS = pickle.load(open(os.path.join(CACHE, 'ltm_chorale_soprano.pkl'), 'rb'))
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
for seq in LTM_SEQS:
    for i, x in enumerate(seq): LTM.update(seq[max(0, i - 3):i], x)


def run_continuous(order, w):
    bits = np.zeros(21); nev = np.zeros(21)
    for pt in LINES:
        T, P, Vv = [], [], []
        for k, v in enumerate(order):
            t, p = VAR[(v, pt)]; T += list(t + k * 8 * BAR); P += list(p); Vv += [v] * len(t)
        if not T: continue
        T = np.array(T); P = np.array(P); end = len(order) * 8 * BAR
        ioi = np.diff(np.r_[T, end])
        stm = PPM(3); hist = []
        for i in range(len(T)):
            x = (((int(P[i] - P[i - 1])) % 12) if i else 'start', dclass(ioi[i]))
            ctx = hist[-3:]; pr = w * LTM.prob(ctx, x) + (1 - w) * stm.prob(ctx, x)
            bits[Vv[i]] += -np.log2(pr); nev[Vv[i]] += 1; stm.update(ctx, x); hist.append(x)
    return bits, nev


ACT = list(range(21)); ic_rows = []
blocks = [[1, 10], [11, 13], [14, 15], [16, 20]]
bl0 = [list(range(a, b + 1)) for a, b in blocks]
for w in [0.0, 0.5]:
    b0, e0 = run_continuous(ACT, w); bpe = b0 / e0; end = bpe[20]
    for nm in ['full', 'within blocks']:
        rng = np.random.default_rng(SEED); E = []
        for _ in range(2000):
            o = [0] + (list(1 + rng.permutation(20)) if nm == 'full' else [x for b in bl0 for x in rng.permutation(b)])
            bb, ee = run_continuous(o, w); E.append(bb[o[-1]] / ee[o[-1]])
        E = np.array(E)
        ic_rows.append(dict(model='continuous lines', w_ltm=w, null=nm, ending_bits=round(float(end), 3),
                            lowest_variation=int(np.argmin(bpe[1:]) + 1), runner_up=int(np.argsort(bpe[1:])[1] + 1),
                            runner_up_bits=round(float(np.sort(bpe[1:])[1]), 3),
                            perm_ending_mean=round(float(E.mean()), 2), share_le=round(float((E <= end).mean()), 4),
                            p=round(float(((E <= end).sum() + 1) / (len(E) + 1)), 4)))
    print('B', w, ic_rows[-2:])
pd.DataFrame(ic_rows).to_csv(f'{OUT}/sens_ic_continuous.csv', index=False)
R['ic_continuous'] = ic_rows

# ------------------------------------------------------------------ C. harmony, strict simultaneity
from music21 import chord as m21chord
THEME = [(0, 0, 7), (0, 2, 3), (1, 0, 5), (1, 2, 7), (2, 0, 8), (2, 2, 5), (3, 0, 7), (3, 2, 2),
         (4, 0, 3), (4, 2, 11), (5, 0, 0), (5, 2, 5), (6, 0, 7), (7, 0, 0)]
C = pd.read_csv(f'{OUT}/theme_location.csv').set_index('var')
hr = []
for v in range(21):
    for idx, (k, beat, pc) in enumerate(THEME):
        t = start(8 * v + 1 + k) + beat * TPQ
        s = N[(N.on <= t) & (N.off > t)]
        if len(s) == 0: continue
        bass = int(s.pitch.min()); pcs = sorted(set(s.pitch % 12))
        root = m21chord.Chord(sorted(s.pitch.unique().tolist())).root().pitchClass if len(pcs) >= 2 else bass % 12
        hr.append(dict(var=v, pos=idx, theme_pc=pc, theme_above_bass=(pc - bass) % 12, root_pc=root))
H = pd.DataFrame(hr); H.to_csv(f'{OUT}/sens_harmony_strict.csv', index=False)
pedv = [v for v in range(1, 21) if C.carrier[v] == 'Ped']; ped = H[H['var'].isin(pedv)]
modal = ped.groupby('pos').root_pc.agg(lambda x: x.value_counts().index[0])
loo = []
for v in pedv:
    mr = ped[ped['var'] != v].groupby('pos').root_pc.agg(lambda x: x.value_counts().index[0])
    hv = H[H['var'] == v].set_index('pos').root_pc
    loo.append(int((hv != mr.reindex(hv.index)).sum()))
hs = {'pedal_variations_root_differences': dict(mean=float(np.mean(loo)), min=min(loo), max=max(loo))}
for v in [11, 12, 13]:
    h = H[H['var'] == v].set_index('pos')
    hs[f'V{v}'] = dict(positions=len(h), bass_equals_theme=int((h.theme_above_bass == 0).sum()),
                       theme_a_sixth_above=int(h.theme_above_bass.isin([8, 9]).sum()),
                       theme_a_third_above=int(h.theme_above_bass.isin([3, 4]).sum()),
                       root_differs_from_pedal_modal=int((h.root_pc != modal.reindex(h.index)).sum()))
R['harmony_strict'] = hs; print('C', hs)
json.dump(R, open(f'{OUT}/sens_summary.json', 'w'), indent=1, default=str)
