"""BWV 582 — analyses beyond the golden-section claim (run after bwv582_analysis.py).
1. Invertible counterpoint V10/V11: octave-equivalence scan of all variation pairs.
2. 'Everything is special': which variations are uniquely extreme in some feature.
3. Golden-section flexibility: which variations some counting convention points to.
4. Intensity curve (mean z of notes, onsets, voices, span).
Outputs go to bwv582_out/."""
import math
from math import comb
import pandas as pd

OUT = 'bwv582_out'
UP, BAR = 384, 1152
d = pd.read_csv(f'{OUT}/notes_clean.csv')


def seg(v, part):
    s = UP + 8 * v * BAR
    x = d[(d.part == part) & (d.on >= s) & (d.on < s + 8 * BAR)].copy()
    x['t'] = x.on - s
    return x.sort_values(['t', 'pitch'])


def line(x, top=True):
    g = x.groupby('t').pitch
    return g.max() if top else g.min()


# 1. invertible counterpoint
a = line(seg(10, 'RH'), False); b = line(seg(11, 'LH'), False)
c = a.index.intersection(b.index); dd = a[c] - b[c]
print('V11 bass notes', len(b), 'shared onsets', len(c), 'exactly an octave', int((dd == 12).sum()))
th10 = line(seg(10, 'Ped'), False); th11 = line(seg(11, 'RH'), True)
ci = th10.index.intersection(th11.index)
print('theme V10 ped -> V11 top, interval counts', (th11[ci] - th10[ci]).value_counts().to_dict())
lines = {}
for v in range(21):
    for p in ['RH', 'LH', 'Ped']:
        x = seg(v, p)
        if len(x) >= 8:
            lines[(v, p, 'top')] = line(x, True); lines[(v, p, 'bot')] = line(x, False)
keys = list(lines); res = []
for i, k1 in enumerate(keys):
    for k2 in keys[i + 1:]:
        if k1[0] == k2[0]: continue
        A, B = lines[k1], lines[k2]; cc = A.index.intersection(B.index)
        if len(cc) < 24: continue
        res.append((k1, k2, len(cc), round(((A[cc] - B[cc]) % 12 == 0).mean(), 2)))
R = pd.DataFrame(res, columns=['a', 'b', 'n', 'pc_equal']).sort_values('pc_equal', ascending=False)
R.to_csv(f'{OUT}/octave_equivalence_pairs.csv', index=False)
best = R.assign(vp=R.apply(lambda r: (r.a[0], r.b[0]), axis=1)).groupby('vp').pc_equal.max().sort_values(ascending=False)
print('best variation pairs', best.head(5).to_dict(), '95th pct', round(best.quantile(.95), 2))

# 2. uniquely extreme variations
F = pd.read_csv(f'{OUT}/variation_features.csv'); Sp = pd.read_csv(f'{OUT}/surprise_by_variation.csv')
V = F[F['var'] >= 1].set_index('var').copy()
V['bits_per_event'] = Sp.set_index('var').bits_per_event
p = d[(d.part == 'Ped') & (d.bar >= 9) & (d.bar <= 168)].copy(); p['v'] = (p.bar - 1) // 8
V['ped16'] = p[(p.off - p.on) <= 100].groupby('v').size().reindex(V.index, fill_value=0)
V['ped_onsets'] = p.groupby('v').on.nunique().reindex(V.index, fill_value=0)
feats = ['notes', 'onsets', 'min_ioi', 'poly', 'ped_frac', 'off8', 'trip', 'parts', 'span', 'mean_pitch',
         'bits_per_event', 'ped16', 'ped_onsets']
uniq = {}
for f in feats:
    s = V[f]
    for val, tag in [(s.max(), 'max'), (s.min(), 'min')]:
        w = s.index[s == val]
        if len(w) == 1: uniq.setdefault(int(w[0]), []).append(f'{f} {tag}')
pd.DataFrame([(k, '; '.join(v)) for k, v in sorted(uniq.items())], columns=['var', 'unique_extremes']).to_csv(
    f'{OUT}/unique_extremes.csv', index=False)

# 3. golden-section conventions
phi = (1 + 5 ** .5) / 2; tg = {}
for N, unit in [(21, 'stmt'), (20, 'var'), (168, 'bar'), (169, 'bar169')]:
    for dirn in ['start', 'end']:
        x = N / phi if dirn == 'start' else N - N / phi
        for rule in ['floor+1', 'round']:
            k = math.floor(x) + 1 if rule == 'floor+1' else round(x)
            v = k - 1 if unit == 'stmt' else k if unit == 'var' else (k - 1) // 8
            tg.setdefault(int(v), []).append(f'{N} {unit} {dirn} {rule}')
pd.DataFrame([(k, '; '.join(v)) for k, v in sorted(tg.items())], columns=['var', 'golden_conventions']).to_csv(
    f'{OUT}/golden_targets.csv', index=False)
T, K = set(tg) & set(range(1, 21)), set(uniq)
print('golden targets', sorted(T), 'uniquely extreme', len(K), 'of 20',
      'P(at least one hit by chance)', round(1 - comb(20 - len(K), len(T)) / comb(20, len(T)), 3))

# 4. intensity
Z = V[['notes', 'onsets', 'poly', 'span']].apply(lambda s: (s - s.mean()) / s.std())
I = Z.mean(axis=1); I.to_csv(f'{OUT}/intensity_by_variation.csv', header=['intensity_z'])
print('intensity', I.round(2).to_dict())

# 5. V12's new figure: alternating step up / third down (a descending chain of thirds)
import numpy as np


def cls(i):
    a = abs(i); c = 0 if a == 0 else 1 if a <= 2 else 2 if a <= 4 else 3
    return int(np.sign(i) * c)


PAT = (1, -2, 1, -2)


def hits(L):
    iv = [cls(i) for i in np.diff(L.values)]
    return [L.index[k] for k in range(len(iv) - 3) if tuple(iv[k:k + 4]) == PAT]


rows = []
for v in range(21):
    for p in ['RH', 'LH', 'Ped']:
        x = seg(v, p)
        if len(x) < 5: continue
        for side in ['top', 'bot']:
            rows.append((v, p, side, len(hits(line(x, side == 'top')))))
P = pd.DataFrame(rows, columns=['var', 'part', 'line', 'desc_thirds'])
P.to_csv(f'{OUT}/thirds_figure_by_variation.csv', index=False)
print('thirds figure per variation', P.groupby('var').desc_thirds.sum().to_dict())
for p in ['Ped', 'RH', 'LH']:
    x = seg(12, p); h = sorted(set(hits(line(x, True)) + hits(line(x, False))))
    print('V12 first entry', p, 'bar', 97 + int(h[0] // BAR), 'beat', round((h[0] % BAR) / 384 + 1, 2),
          'staff-onset positions', len(h))
print('V12 line windows (top and bottom line of each staff, overlapping):', int(P[P['var'] == 12].desc_thirds.sum()))

# 6. intensity: sensitivity (leave one feature out, first principal component) and peak rule
#    peak = a variation whose index exceeds both neighbours (V1 and V20: their one neighbour) and is > 0
def peaks(s):
    out = []
    for v in s.index:
        nb = [s[u] for u in (v - 1, v + 1) if u in s.index]
        if s[v] > 0 and all(s[v] > x for x in nb): out.append(int(v))
    return out


cols4 = ['notes', 'onsets', 'poly', 'span']
Zs = V[cols4].apply(lambda s: (s - s.mean()) / s.std())
variants = {'all four': Zs.mean(axis=1)}
for c in cols4: variants[f'without {c}'] = Zs.drop(columns=c).mean(axis=1)
u, sv, vt = np.linalg.svd(Zs.values - Zs.values.mean(0), full_matrices=False)
pc1 = pd.Series(u[:, 0] * sv[0], index=Zs.index)
if pc1.corr(variants['all four']) < 0: pc1 = -pc1
variants['first principal component'] = pc1
sens = pd.DataFrame([dict(index=k, peaks=' '.join(f'V{p}' for p in peaks(s)),
                          peak_values=' '.join(f'{s[p]:.2f}' for p in peaks(s)), argmax=f'V{int(s.idxmax())}',
                          corr_with_all_four=round(float(s.corr(variants['all four'])), 3)) for k, s in variants.items()])
sens.to_csv(f'{OUT}/intensity_sensitivity.csv', index=False)
print('PC1 share of variance', round(float(sv[0] ** 2 / (sv ** 2).sum()), 3))
print(sens.to_string(index=False))
print('feature correlations', Zs.corr().round(2).to_dict())
