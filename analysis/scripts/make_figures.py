"""Figures 1–6 of the BWV 582 paper, drawn only from the files in bwv582_out/
(run after bwv582_analysis.py, bwv582_ending.py and bwv582_beyond.py).
Each function returns a matplotlib figure; main() saves them as fig1..fig6 PNG files (400 dpi)."""
import json, math

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

D = 'bwv582_out/'
plt.rcParams.update({'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'xtick.labelsize': 7,
                     'ytick.labelsize': 7, 'legend.fontsize': 8, 'legend.frameon': False,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlelocation': 'left',
                     'savefig.dpi': 400, 'savefig.bbox': 'tight', 'pdf.fonttype': 42})
BLUE, ORANGE, TEAL, GREY = '#2F6DB5', '#C05611', '#1d6f66', '#8A8A8A'
COL = {'Ped': BLUE, 'LH': TEAL, 'RH': ORANGE}
ROW = {'Ped': 0, 'LH': 1, 'RH': 2}
S = json.load(open(D + 'summary.json'))


def letter(ax, s, dx=-0.08):
    ax.text(dx, 1.02, s, transform=ax.transAxes, fontweight='bold', fontsize=10, va='bottom', ha='right')


def fig1():
    # Methods:
    # 1. Notes of the right-hand, left-hand and pedal staves, from MIDI compiled from the Mutopia LilyPond source (notated staves only).
    # 2. Theme location: for each 8-bar statement, the staff where the most of the 14 theme notes sound at their beat positions.
    # 3. Fugue entries: the first 7 notes of the theme with exact rhythm and intervals, any transposition; varied entries not counted.
    # 4. b: notes starting in each bar, all staves.
    C = pd.read_csv(D + 'theme_location.csv').set_index('var'); E = pd.read_csv(D + 'fugue_entries.csv')
    F = pd.read_csv(D + 'bar_features.csv').set_index('bar')
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 3.9), sharex=True,
                                 gridspec_kw=dict(height_ratios=[1, 1.25], hspace=0.25))
    for v in range(21):
        p = C.carrier[v]; a1.add_patch(Rectangle((8 * v + 0.5, ROW[p] - 0.38), 8, 0.76, color=COL[p], lw=0))
    for _, r in E.iterrows():
        a1.add_patch(Rectangle((r.bar - 0.5, ROW[r.part] - 0.38), 4, 0.76, color=COL[r.part], lw=0))
    for x, y, t in [(44.5, 0, 'Theme, V0–V10'), (100.5, 2, 'V11–13'), (148.5, 0, 'V16–V20')]:
        a1.text(x, y, t, ha='center', va='center', fontsize=7, color='white')
    a1.text(131, 1, 'V14–15', ha='left', va='center', fontsize=7, color=TEAL)
    a1.axvline(168.5, color='#555555', lw=0.8)
    a1.text(84, 2.7, 'Passacaglia', ha='center', va='bottom', fontsize=8)
    a1.text(230, 2.7, f'Fugue ({len(E)} exact entries)', ha='center', va='bottom', fontsize=8)
    a1.set_yticks([0, 1, 2]); a1.set_yticklabels(['Pedal', 'Left hand', 'Right hand']); a1.set_ylim(-0.6, 2.6)
    a1.set_title('The theme travels from the pedal to the hands and back, then into every staff', pad=16)
    a1.spines['left'].set_visible(False); a1.tick_params(axis='y', length=0)
    a2.plot(F.index, F.notes, color='#6B6B6B', lw=0.7); a2.axvline(168.5, color='#555555', lw=0.8)
    for v in range(1, 21): a2.axvline(8 * v + 0.5, color='#DDDDDD', lw=0.5, zorder=0)
    a2.set_ylabel('Notes per bar'); a2.set_xlabel('Bar'); a2.set_xlim(0, 293); a2.set_ylim(0, F.notes.max() * 1.08)
    letter(a1, 'a', -0.12); letter(a2, 'b', -0.12)
    return fig


LAB = {'mirror-symmetric': 'Mirror-symmetric (any)', 'Stockmeier 1986 (13 groups)': 'Stockmeier 1986, 13 groups',
       'free segmentation': 'Free segmentation (reference)', 'Radulescu 1980 (6 sections)': 'Radulescu 1980, 6 sections',
       'golden, nested (3,5,8,13,16,18)': 'Golden, nested', 'groups of five': 'Groups of five',
       'regular groups (2-5)': 'Regular groups (2–5)', 'simple ratios, nested': 'Simple ratios, nested',
       'Vogelsaenger 1972 (2-3-3-4-3-3-2)': 'Vogelsänger 1972, 2-3-3-4-3-3-2',
       'theme placement + trend': 'Theme placement + trend', 'Wolff 1969 (2-3-4-2-4-3-2)': 'Wolff 1969, 2-3-4-2-4-3-2',
       'theme placement, all cuts': 'Theme placement, all cuts', 'theme placement': 'Theme placement',
       'Williams 1996 (V12 / intermezzo / last two)': 'Williams 1996, V12 / interlude / last two',
       'halves/thirds': 'Halves / thirds', 'Alain: 7 groups of 3': 'Alain, 7 groups of 3',
       'golden, 8 and 13': 'Golden, 8 and 13', 'no blocks': 'No boundaries', 'linear growth': 'Linear growth',
       'golden, 13/21 only': 'Golden, single cut before V13',
       'golden, 13th statement (V12) only': 'Golden, single cut before V12'}


def fam(m):
    if m.startswith('golden') or m.startswith('Alain'): return 'golden'
    if any(m.startswith(k) for k in ['Wolff', 'Vogel', 'Stock', 'Radul', 'Willi']): return 'pub'
    return 'ref' if m == 'free segmentation' else 'ours'


def fig2():
    # Methods:
    # 1. Texture features per variation (V1–V20), from MIDI compiled from the LilyPond source (notated staves only).
    # 2. Each framework = a set of allowed group boundaries; evidence = Normal–Gamma regression on group means, averaged over its allowed sets.
    # 3. Published groupings (Wolff, Vogelsänger, Stockmeier, Radulescu, Williams) as summarised by Paech 2010.
    # 4. Log Bayes factor against free segmentation, computed exactly over all 2^19 boundary sets (uniform prior).
    # 5. Dot = median over 27 settings (3 feature sets × 3 prior scales × 3 variance priors); line = min to max.
    Sm = pd.read_csv(D + 'framework_evidence_summary.csv').rename(columns={'model': 'm'}).sort_values('median')
    col = {'golden': ORANGE, 'pub': BLUE, 'ours': GREY, 'ref': '#000000'}; mk = {'golden': 'D', 'pub': 'o', 'ours': 's', 'ref': '|'}
    fig, ax = plt.subplots(figsize=(6.4, 5.6))
    for i, (_, r) in enumerate(Sm.iterrows()):
        f = fam(r.m); ax.hlines(i, r.lo, r.hi, color=col[f], lw=1.2, alpha=0.45)
        ax.plot(r['median'], i, mk[f], color=col[f], ms=6 if f != 'ref' else 10, mew=2)
    ax.axvline(0, color='#6B6B6B', lw=0.8, ls='--')
    ax.set_yticks(np.arange(len(Sm))); ax.set_yticklabels([LAB[m] for m in Sm.m])
    for t, m in zip(ax.get_yticklabels(), Sm.m):
        t.set_color({'golden': '#9C4A0E', 'pub': '#1F4F8A'}.get(fam(m), '#000000'))
    ax.set_xlabel('Log Bayes factor vs free segmentation (higher = better fit)')
    ax.set_title('Single golden-section boundaries have the lowest median support as a model of texture;\n'
                 'symmetric groupings and free segmentation are indistinguishable at the top')
    ax.margins(y=0.02)
    h = [Line2D([], [], marker='D', color=ORANGE, ls='', label='Golden section / Alain'),
         Line2D([], [], marker='o', color=BLUE, ls='', label='Published grouping'),
         Line2D([], [], marker='s', color=GREY, ls='', label='Other framework'),
         Line2D([], [], color=GREY, lw=1.2, alpha=0.6, label='Range over 27 settings (not a confidence interval)')]
    ax.legend(handles=h, loc='upper center', bbox_to_anchor=(0.4, -0.11), ncol=2)
    return fig


def fig3():
    # Methods:
    # 1. Distance between consecutive variations = Euclidean distance of their standardised texture-feature means (V1–V20).
    # 2. Statistic = sum of distances along an order; lower = smoother succession.
    # 3. a: 20,000 orders shuffled within the theme-placement blocks; b: 5,000 shuffles of V1–V10;
    # 4. c: all 6 orders of V11–V13 (3 distinct sums: an order and its reverse have the same sum).
    o = S['order_smoothness']
    Vm = pd.read_csv(D + 'variation_features.csv').set_index('var').loc[1:20]
    TEX = ['notes', 'onsets', 'min_ioi', 'poly', 'ped_frac', 'off8', 'trip', 'parts']
    Z = Vm[TEX].values; Z = (Z - Z.mean(0)) / Z.std(0, ddof=1)
    dist = lambda i, j: float(np.sqrt(((Z[i - 1] - Z[j - 1]) ** 2).sum()))
    from itertools import permutations
    perm3 = sorted({round(dist(a, b) + dist(b, c), 6) for a, b, c in permutations([11, 12, 13])})
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.5), gridspec_kw=dict(wspace=0.35))
    for ax, (L, f, act, t) in zip(axs[:2], [('a', 'order_within.npy', o['actual'], 'All, shuffled within blocks'),
                                            ('b', 'order_block_V1_V10.npy', o['blocks']['V1-V10']['actual'], 'V1–V10 shuffled')]):
        d = np.load(D + 'draws/' + f); p = ((d <= act).sum() + 1) / (len(d) + 1)
        n, _, _ = ax.hist(d, bins=40, color='#BBBBBB', edgecolor='none'); ax.axvline(act, color=BLUE, lw=1.6)
        ax.set_ylim(0, n.max() * 1.55)
        ax.text(0.97, 0.97, f'Bach\np = {p:.4f}', transform=ax.transAxes, ha='right', va='top', fontsize=7, color=BLUE)
        ax.set_title(t, fontsize=8); ax.set_xlabel('Sum of changes'); ax.set_yticks([]); ax.spines['left'].set_visible(False)
        letter(ax, L)
    ax = axs[2]; act = o['blocks']['V11-V13']['actual']
    for x in perm3:
        b = abs(x - act) < 1e-4; ax.plot([x, x], [0, 1], color=BLUE if b else '#BBBBBB', lw=2.5 if b else 2)
    ax.text(act, 1.06, 'Bach (and its reverse)', ha='center', va='bottom', fontsize=7, color=BLUE)
    ax.set_ylim(0, 1.55); ax.set_xlim(min(perm3) - 0.6, max(perm3) + 0.6)
    ax.set_title('V11–V13, all 6 orders', fontsize=8); ax.set_xlabel('Sum of changes'); ax.set_yticks([])
    ax.spines['left'].set_visible(False); letter(ax, 'c')
    fig.suptitle('V1–V10 follow each other smoothly; V11–V13 take the most contrasting order', x=0.01, ha='left', y=1.04, fontsize=9)
    return fig


def fig4():
    # Methods:
    # 1. Information content (bits per note) from a variable-order Markov model (order <= 3) over pitch-class interval + duration class,
    #    on the top line of each manual staff and the bottom line of the pedal.
    # 2. Model = half long-term (soprano lines of 371 chorales) + half short-term (learns the piece as it is heard, in order).
    # 3. a: mean bits per note of each variation in Bach's order; marker = staff carrying the theme.
    # 4. b: bits per note of whichever variation comes last, over 2,000 random orders of V1–V20 (model re-run for each); line = V20.
    I = pd.read_csv(D + 'surprise_by_variation.csv').set_index('var'); C = pd.read_csv(D + 'theme_location.csv').set_index('var')
    d = np.load(D + 'draws/ending_full.npy'); end = float(I.bits_per_event[20])
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 2.8), gridspec_kw=dict(width_ratios=[1.6, 1], wspace=0.3))
    x = list(range(1, 21)); y = I.loc[x, 'bits_per_event'].values
    a.plot(x, y, color='#999999', lw=0.8, zorder=1)
    for k, (mk, c, l) in {'Ped': ('o', BLUE, 'pedal'), 'RH': ('^', ORANGE, 'right hand'), 'LH': ('s', TEAL, 'left hand')}.items():
        s = [i for i in x if C.carrier[i] == k]; a.scatter(s, I.loc[s, 'bits_per_event'], marker=mk, color=c, s=22, zorder=2, label=f'Theme in {l}')
    a.set_xticks([1, 5, 10, 15, 20]); a.set_xticklabels(['V1', 'V5', 'V10', 'V15', 'V20'])
    a.set_ylabel('Information content (bits/note)'); a.set_xlabel('Variation'); a.set_ylim(0, 7.5); a.set_xlim(0.3, 20.7)
    a.annotate('V20: most\npredictable', xy=(20, y[-1]), xytext=(16.3, 1.1), fontsize=7, arrowprops=dict(arrowstyle='-', lw=0.6, color='#555555'))
    a.legend(loc='lower left', fontsize=7); a.set_title('The piece ends on its most predictable variation (model)')
    b.hist(d, bins=30, color='#BBBBBB', edgecolor='none'); b.axvline(end, color=BLUE, lw=1.6)
    b.text(end + 0.1, b.get_ylim()[1] * 0.92, f'Bach\n{end:.2f} bits', fontsize=7, color=BLUE, va='top')
    b.set_xlabel('Information content of the last variation'); b.set_yticks([]); b.spines['left'].set_visible(False)
    b.set_title(f'Random orders end at {d.mean():.2f} bits on average', fontsize=8)
    letter(a, 'a', -0.1); letter(b, 'b', -0.06)
    return fig


def fig5():
    # Methods:
    # 1. At each of the 14 theme notes, the lowest sounding note (bass) and the chord root (music21 Chord.root) of all sounding notes.
    # 2. Usual root = most frequent root at that position across the variations with the theme in the pedal.
    # 3. Small number = interval of the theme note above the bass (6 = a sixth, 3 = a third, 5 = a fifth, 8 = octave); shade repeats it.
    H = pd.read_csv(D + 'harmony_under_theme.csv'); C = pd.read_csv(D + 'theme_location.csv').set_index('var')
    pedv = [v for v in range(1, 21) if C.carrier[v] == 'Ped']
    theme = H[H['var'] == 0].sort_values('pos').theme.tolist()
    usual = [H[(H['var'].isin(pedv)) & (H.pos == i)].root.mode().iloc[0] for i in range(14)]
    IV = {0: '8', 1: '2', 2: '2', 3: '3', 4: '3', 5: '4', 6: '4', 7: '5', 8: '6', 9: '6', 10: '7', 11: '7'}
    CI = {'6': '#cce3fd', '3': '#caecc8', '5': '#f9dca4', '8': '#e0e0e0'}
    rows = [('Theme', theme, None), ('Usual root', usual, None)]
    for v in (11, 12):
        h = H[H['var'] == v].sort_values('pos')
        rows += [(f'V{v} bass', h.bass.tolist(), (h.theme_above_bass % 12).tolist()), (f'V{v} root', h.root.tolist(), None)]
    fig, ax = plt.subplots(figsize=(7.2, 2.3))
    for r, (lab_, vals, ivs) in enumerate(rows):
        yy = len(rows) - 1 - r
        for i, vv in enumerate(vals):
            if ivs is not None:
                k = IV[int(ivs[i])]; ax.add_patch(Rectangle((i, yy), 1, 1, color=CI.get(k, '#eeeeee'), lw=0))
                ax.text(i + 0.86, yy + 0.18, k, ha='right', va='bottom', fontsize=7, color='#444444')
            ax.text(i + 0.45, yy + 0.5, vv, ha='center', va='center', fontsize=8)
        ax.text(-0.2, yy + 0.5, lab_, ha='right', va='center', fontsize=8)
    ax.set_xlim(0, 14); ax.set_ylim(0, len(rows)); ax.axis('off')
    for yy in range(len(rows) + 1): ax.plot([0, 14], [yy, yy], color='white', lw=1.5)
    ax.set_title('With the theme on top, V11–V12 lay a new bass, mostly a sixth below it', x=-0.12)
    return fig


def fig6():
    # Methods:
    # 1. a: intensity = mean of z-scores of notes per bar, onsets per bar, mean sounding voices and pitch span, per variation.
    # 2. a: shaded = variations that some golden-section convention points to (21 statements, 20 variations, 168/169 bars;
    #    from the start or the end; rounded or truncated).
    # 3. b: lowest right-hand note at each onset in V10 (the sixteenth-note line) and lowest left-hand note at each onset
    #    in V11, raised one octave.
    I = pd.read_csv(D + 'intensity_by_variation.csv').set_index('var').intensity_z
    T = pd.read_csv(D + 'golden_targets.csv')['var'].tolist()
    N = pd.read_csv(D + 'notes_clean.csv'); UP, BAR = 384, 1152

    def low(v, part):
        s = UP + 8 * v * BAR; q = N[(N.part == part) & (N.on >= s) & (N.on < s + 8 * BAR)]
        g = q.groupby('on').pitch.min(); g.index = (g.index - s) / 384; return g
    a_, b_ = low(10, 'RH'), low(11, 'LH'); c = a_.index.intersection(b_.index); k = int(((a_[c] - b_[c]) == 12).sum())
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 5.2), gridspec_kw=dict(height_ratios=[1, 1], hspace=0.6))
    for v in T: a1.axvspan(v - 0.45, v + 0.45, color='#F7D9CA', zorder=0)
    a1.plot(I.index, I.values, '-o', color=BLUE, ms=4, lw=1.5, zorder=2)
    for v in [8, 12, 17, 20]: a1.annotate(f'V{v}', (v, I[v]), xytext=(0, 6), textcoords='offset points', ha='center', fontsize=8)
    a1.axhline(0, color='#6B6B6B', lw=0.6, ls='--')
    a1.set_xticks(range(1, 21)); a1.set_xlabel('Variation'); a1.set_ylabel('Intensity index (mean z)')
    a1.set_title('Intensity peaks at V8, V12 and V17; golden-section points (shaded) cover 4 of 20')
    a1.text(7.55, -1.25, 'golden-section\nconventions', color='#9C4A0E', fontsize=7, ha='center')
    a1.margins(x=0.02, y=0.12); letter(a1, 'a')
    a2.plot(a_.index, a_.values, 'o', color=BLUE, ms=4.5, mfc='none', mew=1.1, label='V10, sixteenth-note line (right hand)')
    a2.plot(b_.index, b_.values + 12, 'x', color=ORANGE, ms=4, mew=1.1, label='V11, bass line (left hand) + 1 octave')
    a2.set_xlabel('Beat within the variation (quarter notes)'); a2.set_ylabel('MIDI pitch')
    a2.set_title(f"V11's bass is V10's line an octave lower: {k} of its {len(b_)} notes")
    a2.legend(loc='upper center', bbox_to_anchor=(0.5, -0.3), ncol=2); a2.margins(y=0.12); letter(a2, 'b')
    return fig


FIGS = {'fig1_theme_journey.png': fig1, 'fig2_framework_evidence.png': fig2, 'fig3_order.png': fig3,
        'fig4_surprise.png': fig4, 'fig5_bass_under_theme.png': fig5, 'fig6_waves_and_inversion.png': fig6}

if __name__ == '__main__':
    for name, f in FIGS.items():
        fig = f(); fig.savefig(name); plt.close(fig); print('saved', name)
