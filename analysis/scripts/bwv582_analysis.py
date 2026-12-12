"""BWV 582 (Passacaglia and Fugue in C minor): all analyses for the paper.

Input : MIDI compiled by make_clean_midi.py from the Mutopia LilyPond source of BWV 582
        (C. F. Peters 8656), notated staves only: tracks 1 (right hand), 2 (left hand), 3 (pedal).
Output: CSV tables and summary.json in ./bwv582_out/, permutation draws in ./bwv582_out/draws/.
Seed  : 1981 for every random draw.
"""
import json, os, pickle, sys, time
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.special import gammaln, logsumexp
from scipy.stats import spearmanr

MIDI = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get("CS_WORKDIR", "."), ".cache/ly/bwv582_clean.midi")
OUT = "bwv582_out"
os.makedirs(f"{OUT}/draws", exist_ok=True)
CACHE = os.path.join(os.environ.get("CS_WORKDIR", "."), ".cache")
os.makedirs(CACHE, exist_ok=True)
SEED = 1981
TPQ = 384; BAR = 3 * TPQ; UP = TPQ; NBARS = 292
start = lambda b: UP + (b - 1) * BAR
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
S = {}  # summary


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- 1. notes
def read_notes(path):
    from music21 import midi
    mf = midi.MidiFile(); mf.open(path); mf.read(); mf.close()
    rows = []
    for ti, name in [(1, 'RH'), (2, 'LH'), (3, 'Ped')]:
        open_, tick = {}, 0
        for e in mf.tracks[ti].events:
            if e.type == 'DeltaTime':
                tick += e.time; continue
            if e.type == midi.ChannelVoiceMessages.NOTE_ON and e.velocity > 0:
                open_.setdefault(e.pitch, []).append(tick)
            elif e.type == midi.ChannelVoiceMessages.NOTE_OFF or (
                    e.type == midi.ChannelVoiceMessages.NOTE_ON and e.velocity == 0):
                if open_.get(e.pitch):
                    rows.append((open_[e.pitch].pop(0), tick, e.pitch, name))
    return pd.DataFrame(rows, columns=['on', 'off', 'pitch', 'part'])


def drop_octave_copies(N):
    """Remove a note when the same part has the pitch an octave lower at the same onset
    lasting at least as long (the MIDI export leaked an octave-up copy of some voices)."""
    keep, removed = [], 0
    for part, q in N.groupby('part'):
        d = {}
        for o, f, p in zip(q.on, q.off, q.pitch):
            d.setdefault((o, p), []).append(f - o)
        dup = np.array([((o, p - 12) in d) and ((f - o) <= max(d[(o, p - 12)]))
                        for o, f, p in zip(q.on, q.off, q.pitch)])
        removed += int(dup.sum()); keep.append(q[~dup])
    return pd.concat(keep).sort_values(['on', 'pitch']).reset_index(drop=True), removed


raw = read_notes(MIDI)
N, removed = raw.sort_values(['on', 'pitch']).reset_index(drop=True), 0  # notated staves only: nothing to remove
N['bar'] = np.where(N.on < UP, 0, (N.on - UP) // BAR + 1).astype(int)
S['notes_raw'] = int(len(raw)); S['source'] = 'LilyPond source, notated staves (make_clean_midi.py)'
S['notes_by_part'] = N.part.value_counts().to_dict()
S['pitch_range_by_part'] = {p: [int(g.pitch.min()), int(g.pitch.max())] for p, g in N.groupby('part')}
S['last_bar'] = int(N.bar.max())
N.to_csv(f"{OUT}/notes_clean.csv", index=False)
log('notes', S['notes_by_part'], 'removed', removed)

# ---------------------------------------------------------------- 2. features per bar
G = 32
feat = []
for b in range(1, NBARS + 1):
    s, e = start(b), start(b) + BAR
    m = N[(N.on < e) & (N.off > s)]
    st = N[(N.on >= s) & (N.on < e)]
    grid = np.arange(s, e, G)
    sounding = [m[(m.on <= g) & (m.off > g)] for g in grid]
    ons = np.sort(st.on.unique()); rel = ons - s
    ioi = np.diff(np.r_[ons, e]) if len(ons) else np.array([BAR])
    feat.append(dict(
        bar=b, notes=len(st), onsets=len(ons),
        min_ioi=np.log2(ioi.min() / TPQ),
        poly=np.mean([len(x) for x in sounding]),
        ped_frac=np.mean([(x.part == 'Ped').any() for x in sounding]),
        off8=np.mean((rel % 192) != 0) if len(rel) else 0.0,
        trip=np.mean(((rel % 64) == 0) & ((rel % 96) != 0)) if len(rel) else 0.0,
        parts=np.mean([x.part.nunique() for x in sounding]),
        span=(m.pitch.max() - m.pitch.min()) if len(m) else 0,
        mean_pitch=st.pitch.mean() if len(st) else np.nan))
F = pd.DataFrame(feat).set_index('bar'); F['mean_pitch'] = F.mean_pitch.interpolate()
F.to_csv(f"{OUT}/bar_features.csv")
TEX = ['notes', 'onsets', 'min_ioi', 'poly', 'ped_frac', 'off8', 'trip', 'parts']
MAN = ['notes', 'onsets', 'min_ioi', 'poly', 'off8', 'trip']
REG = ['span', 'mean_pitch']
P = F.loc[:168].copy(); P['var'] = (P.index - 1) // 8
Vm = P.groupby('var')[TEX + REG].mean()
Vm.to_csv(f"{OUT}/variation_features.csv")
S['notes_per_bar_V20'] = round(float(Vm.loc[20, 'notes']), 2)
S['notes_per_bar_max_variation'] = int(Vm.notes.idxmax())
log('features done')

# ---------------------------------------------------------------- 3. where is the theme
THEME = [(0, 0, 7), (0, 2, 3), (1, 0, 5), (1, 2, 7), (2, 0, 8), (2, 2, 5), (3, 0, 7), (3, 2, 2),
         (4, 0, 3), (4, 2, 11), (5, 0, 0), (5, 2, 5), (6, 0, 7), (7, 0, 0)]
crows = []
for v in range(21):
    r = {'var': v}
    for p in ['RH', 'LH', 'Ped']:
        q = N[N.part == p]; hit = 0
        for k, beat, pc in THEME:
            t = start(8 * v + 1 + k) + beat * TPQ
            h = q[((q.on <= t) & (q.off > t)) | ((q.on >= t) & (q.on < t + TPQ // 2))]
            hit += (h.pitch % 12 == pc).any()
        r[p] = hit / len(THEME)
    crows.append(r)
C = pd.DataFrame(crows).set_index('var'); C['carrier'] = C[['RH', 'LH', 'Ped']].idxmax(axis=1)
C.to_csv(f"{OUT}/theme_location.csv")
S['theme_carrier'] = C.carrier.to_dict()
# blocks of consecutive variations (V1..V20) with the same carrier
blocks, cur = [], [1]
for v in range(2, 21):
    if C.carrier[v] == C.carrier[v - 1]: cur.append(v)
    else: blocks.append(cur); cur = [v]
blocks.append(cur)
S['carrier_blocks'] = [[b[0], b[-1], C.carrier[b[0]]] for b in blocks]
log('carrier blocks', S['carrier_blocks'])


# ---------------------------------------------------------------- 4. boundaries (bar level)
def seg_dp(X, K, minlen=1):
    n = len(X); cs = np.vstack([np.zeros(X.shape[1]), np.cumsum(X, 0)]); cs2 = np.r_[0, np.cumsum((X ** 2).sum(1))]
    cost = lambda i, j: cs2[j] - cs2[i] - ((cs[j] - cs[i]) @ (cs[j] - cs[i])) / (j - i)
    Cm = np.full((K + 1, n + 1), np.inf); Pm = np.zeros((K + 1, n + 1), int); Cm[0, 0] = 0
    for k in range(1, K + 1):
        for j in range(k * minlen, n + 1):
            vals = [(Cm[k - 1, i] + cost(i, j), i) for i in range((k - 1) * minlen, j - minlen + 1)]
            Cm[k, j], Pm[k, j] = min(vals)
    b, j = [], n
    for k in range(K, 0, -1):
        i = Pm[k, j]; b.append(i); j = i
    return sorted(int(x) for x in b)[1:]


FEATS_BAR = TEX + REG
Xb = F[FEATS_BAR].values; Xb = (Xb - Xb.mean(0)) / Xb.std(0)
SEG = {K: seg_dp(Xb, K, minlen=4) for K in range(2, 13)}
S['boundaries_after_bar'] = {K: v for K, v in SEG.items()}  # cut positions = bars elapsed

SPANS = {'whole': (0, 292), 'passacaglia': (0, 168), 'fugue': (168, 292)}
FW_BAR = {'golden (0.382, 0.618)': [0.381966, 0.618034],
          'halves/thirds (1/2, 1/3, 2/3)': [1 / 2, 1 / 3, 2 / 3],
          'simple ratios (+1/4, 3/4)': [1 / 4, 1 / 3, 1 / 2, 2 / 3, 3 / 4],
          'centre (1/2)': [1 / 2]}
TOL = 2


def targets(r): return [(nm, x, a + (b - a) * x) for nm, (a, b) in SPANS.items() for x in r]


def nhits(bset, T): return sum(any(abs(x - t) <= TOL for x in bset) for _, _, t in T)


rng = np.random.default_rng(SEED)
rows = []
for K in [6, 7, 8, 9, 10, 12]:
    bset = [x for x in SEG[K] if x != 168]
    bp = [x for x in bset if x < 168]; bf = [x for x in bset if x > 168]
    sims = []
    for _ in range(5000):
        p = list(rng.choice(np.arange(8, 168, 8), len(bp), replace=False) - rng.integers(0, 2, len(bp)))
        f = []
        while len(f) < len(bf):
            x = int(rng.integers(172, 289))
            if all(abs(x - y) >= 4 for y in f): f.append(x)
        sims.append(p + f)
    for name, r in FW_BAR.items():
        T = targets(r); h = nhits(bset, T); nh = np.array([nhits(s, T) for s in sims])
        hit_at = [f"{nm} {x:.3f} ({t:.1f})" for nm, x, t in T if any(abs(b - t) <= TOL for b in bset)]
        rows.append(dict(K=K, framework=name, targets=len(T), hits=h, expected_by_chance=round(nh.mean(), 2),
                         p=round(((nh >= h).sum() + 1) / (len(nh) + 1), 4), hit_at="; ".join(hit_at)))
pd.DataFrame(rows).to_csv(f"{OUT}/bar_level_framework_tests.csv", index=False)
log('bar-level tests done')

# ---------------------------------------------------------------- 5. Bayesian comparison (variation level)
def prep(cols):
    Y = Vm.loc[1:20, cols].values; return (Y - Y.mean(0)) / Y.std(0, ddof=1)


def ml_reg(Z, X, k0, a0, b0):
    n = len(Z); V0i = k0 * np.eye(X.shape[1]); Vni = V0i + X.T @ X; Vn = np.linalg.inv(Vni)
    ld0 = np.linalg.slogdet(V0i)[1]; ldn = np.linalg.slogdet(Vni)[1]; an = a0 + n / 2; tot = 0
    for f in range(Z.shape[1]):
        y = Z[:, f]; mn = Vn @ X.T @ y; bn = b0 + 0.5 * (y @ y - mn @ Vni @ mn)
        tot += 0.5 * (ld0 - ldn) + a0 * np.log(b0) - an * np.log(bn) + gammaln(an) - gammaln(a0) - n / 2 * np.log(2 * np.pi)
    return tot


def X_seg(cuts, n=20):
    b = [1] + sorted(cuts) + [21]; X = np.zeros((n, len(b) - 1))
    for k in range(len(b) - 1): X[b[k] - 1:b[k + 1] - 1, k] = 1
    return X


def subsets(Sx):
    Sx = list(Sx); return [set(c) for r in range(len(Sx) + 1) for c in combinations(Sx, r)]


XTREND = ((np.arange(1, 21) - 10.5) / 9.5)[:, None]
cb = [b[0] for b in blocks[1:]]  # carrier change points (start of a new block)
MODELS = {
    'no blocks': [set()],
    'golden, 13/21 only': [{13}],
    'golden, 13th statement (V12) only': [{12}],
    'Alain: 7 groups of 3': [{3, 6, 9, 12, 15, 18}],
    'golden, 8 and 13': [{13}, {8}, {8, 13}],
    'golden, nested (3,5,8,13,16,18)': [s for s in subsets({3, 5, 8, 13, 16, 18}) if s & {8, 13}],
    'halves/thirds': [{11}, {7}, {14}, {7, 14}],
    'simple ratios, nested': [s for s in subsets({5, 7, 10, 11, 14, 16}) if s & {7, 10, 11, 14}],
    'groups of five': [{6, 11, 16}],
    'regular groups (2-5)': [set(range(3, 21, 2)), {4, 7, 10, 13, 16, 19}, {5, 9, 13, 17}, {6, 11, 16}],
    'mirror-symmetric': [s | {22 - c for c in s} for s in subsets(range(2, 12))],
    # published groupings (via Paech 2010); cut c = a new group starts at Vc
    'Wolff 1969 (2-3-4-2-4-3-2)': [{3, 6, 10, 12, 16, 19}],
    'Vogelsaenger 1972 (2-3-3-4-3-3-2)': [{3, 6, 9, 13, 16, 19}],
    'Stockmeier 1986 (13 groups)': [{3, 4, 5, 6, 9, 10, 12, 13, 16, 17, 18, 19}],
    'Radulescu 1980 (6 sections)': [{6, 10, 13, 16, 18}],
    'Williams 1996 (V12 / intermezzo / last two)': [{13, 16, 19}],
    'theme placement': [s for s in subsets(cb) if s],
    'theme placement, all cuts': [set(cb)],
}
rngF = np.random.default_rng(SEED)
FREE = [set(int(x) for x in np.arange(2, 21)[rngF.random(19) < 0.5]) for _ in range(20000)]
FREES = {sd: [set(int(x) for x in np.arange(2, 21)[r.random(19) < 0.5]) for _ in range(20000)]
         for sd, r in [(s_, np.random.default_rng(s_)) for s_ in (SEED, 1, 2)]}
mc_check = []


def free_exact(Z, k0, a0, b0):
    """Exact log evidence of free segmentation: the average over all 2^19 boundary sets (uniform prior)
    of the Normal-Gamma marginal likelihood. With segment indicators, X'X is diagonal, so each set's
    marginal depends only on segment sizes n_j and sums S_j: Vn^-1 = diag(k0 + n_j)."""
    n, F = Z.shape; M = np.arange(2 ** (n - 1), dtype=np.int64)
    cur = np.zeros((len(M), F)); cnt = np.zeros(len(M)); q = np.zeros((len(M), F)); ld = np.zeros(len(M))
    for i in range(n):
        if i > 0:  # a boundary before position i (cut value i+1) when bit i-1 is set
            cut = ((M >> (i - 1)) & 1).astype(bool)
            q[cut] += cur[cut] ** 2 / (k0 + cnt[cut])[:, None]; ld[cut] += np.log(k0) - np.log(k0 + cnt[cut])
            cur[cut] = 0; cnt[cut] = 0
        cur += Z[i]; cnt += 1
    q += cur ** 2 / (k0 + cnt)[:, None]; ld += np.log(k0) - np.log(k0 + cnt)
    an = a0 + n / 2; yy = (Z ** 2).sum(0)
    bn = b0 + 0.5 * (yy[None, :] - q)
    l = (0.5 * ld[:, None] + a0 * np.log(b0) - an * np.log(bn) + gammaln(an) - gammaln(a0) - n / 2 * np.log(2 * np.pi)).sum(1)
    return logsumexp(l) - np.log(len(M))


def evid(Z, sets, k0, a0, b0, trend=False):
    l = np.array([ml_reg(Z, np.c_[X_seg(s), XTREND] if trend else X_seg(s), k0, a0, b0) for s in sets])
    return logsumexp(l) - np.log(len(l))


grid = []
FEATSETS = {'all texture': TEX, 'manual texture only': MAN, 'texture + register': TEX + REG}
for fn, cols in FEATSETS.items():
    Z = prep(cols)
    for k0 in [0.1, 1.0, 10.0]:
        for ab in [0.5, 1.0, 2.0]:
            out = {m: evid(Z, sets, k0, ab, ab) for m, sets in MODELS.items()}
            out['free segmentation'] = free_exact(Z, k0, ab, ab)
            mc_check.append(dict(features=fn, k0=k0, ab=ab, exact=out['free segmentation'],
                                 **{f'mc_seed{sd}': evid(Z, FREES[sd], k0, ab, ab) for sd in FREES}))
            out['linear growth'] = ml_reg(Z, np.c_[np.ones(20), XTREND], k0, ab, ab)
            out['theme placement + trend'] = evid(Z, MODELS['theme placement'], k0, ab, ab, trend=True)
            for m, v in out.items():
                grid.append(dict(features=fn, k0=k0, ab=ab, model=m, lbf_vs_free=v - out['free segmentation']))
Gd = pd.DataFrame(grid)
Gd['rank'] = Gd.groupby(['features', 'k0', 'ab']).lbf_vs_free.rank(ascending=False)
Gd.to_csv(f"{OUT}/framework_evidence_grid.csv", index=False)
summ = Gd.groupby('model').agg(median=('lbf_vs_free', 'median'), lo=('lbf_vs_free', 'min'),
                               hi=('lbf_vs_free', 'max'), times_best=('rank', lambda r: int((r == 1).sum())))
summ.sort_values('median', ascending=False).to_csv(f"{OUT}/framework_evidence_summary.csv")
S['framework_evidence'] = summ.round(2).to_dict(orient='index')
pd.DataFrame(mc_check).to_csv(f"{OUT}/free_segmentation_exact_vs_mc.csv", index=False)
mcc = pd.DataFrame(mc_check)
S['free_exact_vs_mc_max_abs_diff'] = float(max((mcc[c] - mcc.exact).abs().max() for c in mcc if c.startswith('mc_seed')))
Gd.pivot_table(index='model', columns='rank', values='lbf_vs_free', aggfunc='count', fill_value=0).to_csv(
    f"{OUT}/framework_rank_distribution.csv")
log('bayes grid done')

# ---------------------------------------------------------------- 6. order smoothness
Zt = prep(TEX); Dm = np.sqrt(((Zt[:, None] - Zt[None]) ** 2).sum(-1))
path = lambda o: float(sum(Dm[o[i], o[i + 1]] for i in range(len(o) - 1)))
obs = path(list(range(20)))
bl0 = [[v - 1 for v in b] for b in blocks]
rng = np.random.default_rng(SEED)
full = np.array([path(rng.permutation(20)) for _ in range(20000)])
within = np.array([path([x for b in bl0 for x in rng.permutation(b)]) for _ in range(20000)])
order = {'actual': obs, 'full_mean': float(full.mean()), 'full_share_le': float((full <= obs).mean()),
         'within_mean': float(within.mean()), 'within_share_le': float((within <= obs).mean()), 'blocks': {},
         'full_p': float(((full <= obs).sum() + 1) / (len(full) + 1)), 'within_p': float(((within <= obs).sum() + 1) / (len(within) + 1))}
np.save(f"{OUT}/draws/order_full.npy", full); np.save(f"{OUT}/draws/order_within.npy", within)
for b in bl0:
    if len(b) > 2:
        a = path(b); nn = np.array([path(list(rng.permutation(b))) for _ in range(5000)])
        np.save(f"{OUT}/draws/order_block_V{b[0] + 1}_V{b[-1] + 1}.npy", nn)
        order['blocks'][f"V{b[0] + 1}-V{b[-1] + 1}"] = dict(actual=a, mean=float(nn.mean()), share_le=float((nn <= a).mean()), p=float(((nn <= a).sum() + 1) / (len(nn) + 1)))
S['order_smoothness'] = order
adj = pd.Series([Dm[i, i + 1] for i in range(19)], index=[f"V{i + 1}-V{i + 2}" for i in range(19)])
adj.to_csv(f"{OUT}/adjacent_distance.csv", header=['distance'])
log('order done', round(obs, 2), order['within_share_le'])

# ---------------------------------------------------------------- 7. surprise (information content)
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

ltm_path = os.path.join(CACHE, 'ltm_chorale_soprano.pkl')
if os.path.exists(ltm_path):
    LTM_SEQS = pickle.load(open(ltm_path, 'rb'))
else:
    from music21 import corpus
    LTM_SEQS = []
    for sc in corpus.chorales.Iterator(returnType='stream'):
        try:
            ons = sorted(dict((float(n.offset), n.pitches[-1].midi) for n in sc.parts[0].flatten().notes).items())
            LTM_SEQS.append([(((m - ons[k - 1][1]) % 12) if k else 'start',
                              dclass(((ons[k + 1][0] - o) if k + 1 < len(ons) else 1.0) * TPQ))
                             for k, (o, m) in enumerate(ons)])
        except Exception:
            pass
    pickle.dump(LTM_SEQS, open(ltm_path, 'wb'))
S['ltm_corpus'] = dict(melodies=len(LTM_SEQS), events=int(sum(map(len, LTM_SEQS))))

ALPHA = len(['start'] + list(range(12))) * 11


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


def run_model(order, w=0.5):
    stm = {pt: PPM(3) for pt in LINES}; hist = {pt: [] for pt in LINES}
    bits = np.zeros(21); nev = np.zeros(21); line = {pt: np.full(21, np.nan) for pt in LINES}
    for v in order:
        for pt in LINES:
            b = 0.0; n = 0
            for x in SEQ[v][pt]:
                ctx = hist[pt][-3:]; p = w * LTM.prob(ctx, x) + (1 - w) * stm[pt].prob(ctx, x)
                b += -np.log2(p); n += 1; stm[pt].update(ctx, x); hist[pt].append(x)
            bits[v] += b; nev[v] += n
            if n: line[pt][v] = b / n
    return bits, nev, line


ACT = list(range(21))
bits, nev, line = run_model(ACT)
IC = pd.DataFrame({'bits': bits, 'events': nev, 'bits_per_event': bits / nev, 'bits_per_bar': bits / 8,
                   **{f'line_{k}_bits_per_event': v for k, v in line.items()}}); IC.index.name = 'var'
IC.to_csv(f"{OUT}/surprise_by_variation.csv")
S['ending_bits_per_event'] = float(bits[20] / nev[20])
S['ped_line_bits_V1_V3'] = [round(float(line['Ped'][v]), 2) for v in (1, 2, 3)]
S['lowest_bits_per_event_variation'] = int(IC.bits_per_event.loc[1:].idxmin())

perm_rows = []
for w in [0.0, 0.25, 0.5, 0.75]:  # 0.0 = short-term model only (no chorale corpus)
    b0, e0, _ = run_model(ACT, w); tot = b0.sum(); end = b0[20] / e0[20]
    for nm in ['full', 'within blocks']:
        rng = np.random.default_rng(SEED); T, E = [], []
        for _ in range(2000):
            o = [0] + (list(1 + rng.permutation(20)) if nm == 'full' else [x + 1 for b in bl0 for x in rng.permutation(b)])
            bb, ee, _ = run_model(o, w); T.append(bb.sum()); E.append(bb[o[-1]] / ee[o[-1]])
        T, E = np.array(T), np.array(E)
        if w == 0.5: np.save(f"{OUT}/draws/ending_{nm.replace(' ', '_')}.npy", E)
        perm_rows.append(dict(w_ltm=w, null=nm, total_bits=round(tot, 1), perm_total_mean=round(T.mean(), 1),
                              share_total_le=round((T <= tot).mean(), 4), ending_bits=round(end, 2),
                              perm_ending_mean=round(E.mean(), 2), share_ending_le=round((E <= end).mean(), 4),
                              p_ending=round(((E <= end).sum() + 1) / (len(E) + 1), 4)))
    log('surprise perms w', w)
pd.DataFrame(perm_rows).to_csv(f"{OUT}/order_surprise_tests.csv", index=False)
S['surprise_tests'] = perm_rows

# ---------------------------------------------------------------- 8. harmony under the theme
from music21 import chord as m21chord
hrows = []
for v in range(21):
    for idx, (k, beat, pc) in enumerate(THEME):
        t = start(8 * v + 1 + k) + beat * TPQ
        s = N[((N.on <= t) & (N.off > t)) | ((N.on > t) & (N.on < t + TPQ // 4))]
        if len(s) == 0: continue
        bass = int(s.pitch.min()); pcs = sorted(set(s.pitch % 12))
        root = m21chord.Chord(sorted(s.pitch.unique().tolist())).root().pitchClass if len(pcs) >= 2 else bass % 12
        hrows.append(dict(var=v, pos=idx, theme=NAMES[pc], theme_pc=pc, bass=NAMES[bass % 12],
                          theme_above_bass=(pc - bass) % 12, root=NAMES[root], root_pc=root))
H = pd.DataFrame(hrows); H.to_csv(f"{OUT}/harmony_under_theme.csv", index=False)
pedv = [v for v in range(1, 21) if C.carrier[v] == 'Ped']
ped = H[H['var'].isin(pedv)]
modal = ped.groupby('pos').root_pc.agg(lambda x: x.value_counts().index[0])
loo = []
for v in pedv:
    mr = ped[ped['var'] != v].groupby('pos').root_pc.agg(lambda x: x.value_counts().index[0])
    loo.append(int((H[H['var'] == v].set_index('pos').root_pc != mr).sum()))
harm = {'pedal_variations_root_differences': dict(mean=float(np.mean(loo)), min=min(loo), max=max(loo))}
for v in [11, 12, 13]:
    h = H[H['var'] == v].set_index('pos')
    harm[f'V{v}'] = dict(bass_equals_theme=int((h.theme_above_bass == 0).sum()),
                         theme_a_sixth_above=int(h.theme_above_bass.isin([8, 9]).sum()),
                         theme_a_third_above=int(h.theme_above_bass.isin([3, 4]).sum()),
                         root_differs_from_pedal_modal=int((h.root_pc != modal).sum()))
S['harmony'] = harm

# ---------------------------------------------------------------- 9. fugue subject entries
OFFS = [0, 2, 3, 5, 6, 8, 9]; INTS = [0, -4, -2, 0, 1, -2, 0]
ent = []
for p in ['RH', 'LH', 'Ped']:
    q = N[(N.part == p) & (N.on >= start(169) - TPQ)]
    by_on = q.groupby('on').pitch.apply(lambda s: set(s % 12)).to_dict()
    for t, pcset in by_on.items():
        for p0 in pcset:
            if all(((p0 + iv) % 12) in by_on.get(t + o * TPQ, set()) for o, iv in zip(OFFS, INTS)):
                ent.append(dict(part=p, bar=int((t - UP) // BAR + 1), first_note=NAMES[p0]))
E = pd.DataFrame(ent).sort_values('bar'); E.to_csv(f"{OUT}/fugue_entries.csv", index=False)
S['fugue_entries'] = E.to_dict(orient='records')

json.dump(S, open(f"{OUT}/summary.json", 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
log('done')
