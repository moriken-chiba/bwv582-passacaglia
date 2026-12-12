<div class="titleblock">
<div class="track">alphaXiv AI Track · AI-generated research</div>
<h1 class="ptitle">Beyond the Golden Section</h1>
<div class="psub">A Computational Study of Thematic Transformation, Texture and Predictability in Bach's Passacaglia BWV 582</div>
<div class="pauthor">Ken Mori</div>
<div class="paff">Independent researcher, Chiba, Japan</div>
<div class="pdate">December 2026 · version 1.1</div>
</div>

<div class="aibox">

**AI involvement.** The analyses, code, figures and text of this paper were produced by a generative AI, Claude (Claude Opus 5.5, Anthropic), under the author's direction. The author chose the topic and its questions, checked the musical readings against the score, and takes responsibility for the content. The draft was revised in response to six rounds of informal mock review by another generative AI, ChatGPT; these do not constitute peer review.

</div>

<div class="abstract">

**Abstract.** Bach's Passacaglia in C minor, BWV 582, is often said to place a special variation at the golden section of its 21 statements of the theme. We test this and related proportional readings against the notated score, and ask which other measurable properties organise the piece. From a public-domain LilyPond encoding of the Peters edition we compile the three notated staves, measure the texture of every bar, locate the theme in each statement, and compare named frameworks — golden-section, integer-ratio and the groupings proposed in the musicological literature — by exact Bayesian evidence over 27 model settings. Golden-section frameworks receive little support as models of the measured textural structure: a single boundary at the golden section fits the texture less well than an unconstrained segmentation in all 27 settings, and in median less well than no boundary at all. In the main analysis, symmetric groupings ranked highest in median, though not distinguishably from an unconstrained segmentation; the nested golden-section framework, which allows several boundaries, fares much better than the single boundaries. The low support for single-boundary golden-section models is robust to an alternative prior on the number of boundaries and to principal-component features, whereas the ranking of the leading frameworks varies. The observation that "a special variation lies at the golden section" cannot discriminate: depending on how one counts, the golden section points to one of four variations, and eight of the twenty variations are uniquely extreme in at least one measured feature, so a random arrangement would satisfy the argument with probability 0.90 (0.84 if the blocks of the theme's placement are kept). These probabilities condition on the eight variations labelled extreme in the observed order; information content and extreme labels are not recomputed after permutation. Three further properties are measured. At the midpoint the theme moves from the pedal to the top voice by invertible counterpoint: 48 of the 50 bass notes of V11 are the sixteenth-note line of V10 an octave lower, the two exceptions forming the cadence. The next variation, V12, keeps the theme on top and passes a figure found nowhere else in the passacaglia — a falling chain of thirds — from the pedal to the right and left hands. Finally, under an information-content model the last variation is the most predictable material of the twenty under every coding tried, so the variation with the highest mean number of simultaneously sounding notes is also the one with the lowest information content per event under the tested encodings; whether its placement last is unusual depends on how the variation boundaries are coded. These results are exploratory and rest on a single piece. The analyses identify measurable patterns of thematic transformation, counterpoint and model-based predictability that complement proportional readings.

</div>

## 1. Introduction

The question behind this paper is why the Passacaglia in C minor is so compelling. Beauty cannot be measured directly. What can be measured are properties of the structure that plausibly support it, and each such property can be compared with chance.

Proportion is the most familiar answer. For BWV 582 one version of the claim runs as follows: the 21 statements of the eight-bar theme divided by the golden ratio give 12.98, so the thirteenth statement (the twelfth variation, V12) marks the golden section; V12 is singular because only there does the pedal move in sixteenth notes; and the bar count gives the same point, 169 ÷ 1.618 ≈ 104 ([Mariottini 2018](https://www.diva-portal.org/smash/get/diva2:1258071/FULLTEXT01.pdf)). A wider tradition reads Bach's works through integer ratios of bar counts ([Tatlow 2015](https://doi.org/10.1017/cbo9781316105061) [not read in full]), a reading that has been contested ([Melamed 2021](https://doi.org/10.1017/s1478570620000305) [not read in full]). The organist Marie-Claire Alain grouped the 21 statements as seven groups of three [secondary source only].

The analytical literature on the form of BWV 582, as summarised by [Paech 2010](https://www.dlib.si/stream/URN:NBN:SI:DOC-HEVF77SR/536528e8-7298-49a0-994c-0fc44fd8964e/PDF), divides into two camps. One finds an axially symmetric plan: Wolff (1969) groups the twenty variations 2-3-4-2-4-3-2, Vogelsänger (1972) 2-3-3-4-3-3-2, and Stockmeier (1986) into thirteen symmetric groups. The other finds a principle of growth: Radulescu (1980) hears six sections, each with its own intensification, and Kobayashi (1995) argues from rhythm alone that note values shrink towards a climax at the end. Williams (1996) names V12 and the last two variations as points of tension and regards further grouping as problematic [all as summarised by Paech 2010; originals not read]. Paech herself argues that Pachelbel's Ciacona in D minor, copied in the same manuscript (the Andreas-Bach-Buch), served as the model for variations 3 to 17.

In the proportional readings examined here — Mariottini's golden section and Alain's grouping — the boundaries or the special point are chosen by the analyst and the proportion is checked afterwards; the same is true, in a weaker sense, of the published groupings, which are argued from the score but not from an explicit criterion. This paper complements these readings with explicit, reproducible procedures. Boundaries are found from the score by an algorithm; the number of ways one could have computed a proportion is built into the test; and where proportion receives little support we measure other properties with tools from information science: segmentation, Bayesian model comparison, permutation tests and a predictive model of melodic expectation in the tradition of [Conklin & Witten 1995](https://doi.org/10.1080/09298219508570672) [not read in full], [Pearce & Wiggins 2004](https://doi.org/10.1080/0929821052000343840) [not read in full] and [Pearce 2018](https://doi.org/10.1111/nyas.13654) [not read in full], built on the PPM compression scheme of [Cleary & Witten 1984](https://doi.org/10.1109/tcom.1984.1096090) [not read in full]. Information content in this sense is a property of a model's predictions, not a measurement of a listener's experience; the link to the psychology of expectation ([Huron 2006](https://doi.org/10.7551/mitpress/6575.001.0001) [not read in full]) is a hypothesis, not a result.

This is the second study by the same author with the same method — public code, every result compared with chance — after a study of the diminished seventh in Bach's chorales. All analyses in this paper are exploratory: several were devised after the data had been seen, and we say so where it matters.

## 2. Data and methods

**Score and data preparation.** We used the Mutopia Project encoding of BWV 582 (LilyPond source, after C. F. Peters 8656, public domain). The MIDI file distributed with it is not a faithful rendering of the notation: its MIDI `\score` block adds organ-registration doublings (`\transpose c c' \right`, `\transpose c c' \left`, `\transpose c c, \pedal`, `\transpose c c' \pedal`), and LilyPond 2.8 merged some of these copies into the tracks of the notated staves. We therefore did not use that file. Instead, `make_clean_midi.py` replaces the MIDI `\score` of the source with one that holds only the three notated staves — right hand, left hand and pedal — and compiles it with LilyPond 2.25 (convert-ly applied; three layout-only Scheme settings that current LilyPond rejects were removed; compilation completes without errors). The result has 3,043 right-hand, 1,579 left-hand and 856 pedal notes. The piece opens with a quarter-note upbeat, which we count as bar 0 (384 MIDI ticks; a bar is 1,152 ticks); the analysis covers bars 1–292, of which the passacaglia occupies 168 (21 statements × 8 bars) and the fugue 124. Variation *v* (V0 = the opening statement, V1–V20 the variations) occupies bars 8*v*+1 to 8*v*+8; a note that leads into the next variation is counted in the variation whose bars contain it (the pedal's A♭ in bar 96 counts in V11, not in V12). LilyPond's MIDI output does not realise ornaments.

An earlier version of this analysis used the distributed MIDI and removed the copies by rule (a note was dropped when the same staff held the note an octave lower at the same onset). Compared with the notated staves, that rule kept 103 fewer right-hand and 8 fewer left-hand notes than the notation has — genuine octaves and unisons — and kept 12 notes the notation does not have. All results below are computed from the notated staves; the earlier data are kept for comparison only.

**Texture.** For every bar we computed notes, onsets, the shortest inter-onset interval (log₂ in quarter notes), the mean number of sounding notes (sampled every 32 MIDI ticks, a twelfth of a quarter note), the share of time the pedal sounds, the share of onsets that lie off the eighth-note grid (sixteenths, but also any other off-grid position), the share of onsets that lie on the sixteenth-triplet grid but not on the sixteenth grid (an approximation to triplets), the mean number of sounding staves, pitch span and mean pitch. "Sounding notes" counts the note events sounding at a sampling point, not distinct pitches or voices (a pitch doubled in two staves counts twice). Variation features are means over the eight bars. None of these features measures loudness: on the organ, loudness depends on registration, which the score does not fix.

**Theme location.** In each statement and each staff we counted how many of the fourteen theme pitch classes are present at their metrical positions (sounding at that moment, or beginning within half a beat after it), and assigned the theme to the staff with the highest share (Figure 1). The share is not always 14/14: in the pedal it is 8/14 in V5 and V18, where the theme is varied rhythmically; in the left hand 9/14 in V15; the full table is in Appendix A.

{{FIG:fig1_en}}

**Bar-level boundaries.** A least-squares segmentation by dynamic programming (minimum segment four bars) gave *K* = 2–12 segments. For *K* ∈ {6, 7, 8, 9, 10, 12}, boundaries were compared with golden-section and integer-ratio targets with a tolerance of ±2 bars, against a null of 5,000 random boundary sets. The test is conditional: the numbers of boundaries in the passacaglia and in the fugue are fixed at the observed numbers, and the boundary at bar 168 (the end of the passacaglia, present in every segmentation) is excluded from both the observed and the random sets. Random passacaglia boundaries fall at a variation boundary or one bar before it, because the segmentation itself only places them there; random fugue boundaries fall anywhere, at least four bars apart. *p* = (*b* + 1)/(*B* + 1).

**Framework comparison.** At the level of variations, each framework is a set of allowed boundary sets *B*. For a boundary set, the variation features (standardised to mean 0 and SD 1 across V1–V20) are modelled feature by feature as segment means plus noise: *y* = *X*β + ε, with *X* the segment indicator matrix, ε ~ N(0, σ²I), β | σ² ~ N(0, σ²*k*₀⁻¹I) and σ² ~ Inverse-Gamma(*a*₀, *b*₀). The marginal likelihood is the standard Normal–Gamma result,

log *p*(*y* | *B*) = ½ log|*k*₀I| − ½ log|*V*ₙ⁻¹| + *a*₀ log *b*₀ − *a*ₙ log *b*ₙ + log Γ(*a*ₙ) − log Γ(*a*₀) − (*n*/2) log 2π,

with *V*ₙ⁻¹ = *k*₀I + *X*ᵀ*X*, *a*ₙ = *a*₀ + *n*/2 and *b*ₙ = *b*₀ + ½(*y*ᵀ*y* − *m*ₙᵀ*V*ₙ⁻¹*m*ₙ), *m*ₙ = *V*ₙ*X*ᵀ*y*, summed over features. Features are treated as conditionally independent; several are correlated, so the product double-counts shared information, which can change both the size of Bayes factors and the ranking of frameworks. As a sensitivity check (`bwv582_sensitivity.py`) we therefore repeated the comparison on whitened principal components of each feature set (the components explaining at least 90% of the variance: four or five). A framework's evidence is the average of this likelihood over its allowed boundary sets (a uniform prior within the framework). A prior uniform over boundary sets places a Binomial(19, 0.5) prior on the number of boundaries, favouring about nine or ten; as a second sensitivity check we used a prior uniform over the number of boundaries (and uniform over the sets with that number), for free segmentation and for every framework that allows more than one set. The reference, free segmentation, averages over all 2¹⁹ = 524,288 boundary sets. Because *X*ᵀ*X* is diagonal for segment indicators, each set's likelihood depends only on segment sizes and sums, and the average is computed exactly by enumeration (checked against brute force on a 10-variation example). An earlier Monte Carlo approximation (20,000 sets) differed from the exact value by up to 4.9 log units, depending on the random seed; all values here are exact. The comparison was repeated for 27 settings: three feature sets (all texture features; manual texture only; texture plus register) × *k*₀ ∈ {0.1, 1, 10} × *a*₀ = *b*₀ ∈ {0.5, 1, 2}. "Linear growth" replaces segment means by a straight line over V1–V20. The published groupings were entered exactly as summarised by Paech (2010).

**Order.** The smoothness of an order is the summed Euclidean distance between consecutive variations in standardised texture space. Bach's order is compared with random permutations — unrestricted, or within blocks that share the theme's placement (V1–V10, V11–V13, V14–V15, V16–V20). These nulls ask whether the actual order is smoother than other orders of the same material; they do not respect harmonic or voice-leading constraints between variations, and so are not a population of musically possible orders. Monte Carlo *p*-values are (*b* + 1)/(*B* + 1), where *b* of *B* random orders are as smooth as Bach's or smoother.

**Information content.** A variable-order Markov model in the PPM family (maximum order 3; Witten–Bell-style interpolation: at each order the estimate is (*c*(*x*) + *T*·*p*ₗₒ𝓌ₑᵣ)/(*C* + *T*), where *c*(*x*) is the count of symbol *x* after the context, *C* the total count and *T* the number of distinct symbols seen after it; the base distribution is uniform over the 143 possible symbols, so no symbol has probability zero) predicts each note from up to three preceding ones. A symbol is a pair of pitch-class interval from the preceding note (mod 12, or "start") and duration class (the time to the next onset, in eleven classes: ten values from a thirty-second note to a dotted half, matched within 0.03 of a quarter note, and one class for all other values; 13 × 11 = 143 symbols). Three lines are modelled: the highest note of each right- and left-hand onset and the lowest note of each pedal onset. The long-term model was trained on the soprano lines of 371 chorales in the music21 corpus (19,021 events). The short-term model learns the piece as it is heard, line by line, in the order of the variations, and is updated only after each note has been predicted, so no future information enters a prediction. The two predictions are mixed linearly, *p* = *w*·*p*ₗₜₘ + (1 − *w*)·*p*ₛₜₘ, with *w* = 0.5 and, as sensitivity checks, *w* = 0.75, 0.25 and 0 (the piece alone, without the chorale corpus). Information content is *I*(*x*) = −log₂ *p*(*x* | context), summed over the three lines and divided by their number of notes. Lines are encoded variation by variation: the first note of a variation in each line takes the symbol "start" in place of an interval, and the duration class of its last note is the time to the end of the variation, not to the next onset. The short-term model, however, keeps its history across the boundary. The model is thus a concatenation of variation-wise encodings, not a model of continuous listening. As a sensitivity check, a continuous encoding takes the first interval of each variation from the previous variation's last note and the last duration from the next onset across the boundary, for whatever order is being tested. Because a symbol contains the time to the next onset, its information content is a code length assigned after that onset is known, not a prediction made before the note sounds.

**Harmony and counterpoint.** Under each note of the theme we recorded the lowest sounding note and the chord root (music21 `Chord.root()`) of the notes sounding at that moment together with any note that begins within a sixteenth note after it (to catch an accompaniment that enters just after the beat); a strict version uses only the notes sounding at that moment. MIDI pitches carry no spelling, so roots are pitch classes without enharmonic information. For counterpoint we compared, for every pair of variations and every pair of staff lines (highest or lowest note of each onset in each staff), the pitch classes at the onsets the two lines share; the statistic is the share of shared onsets with the same pitch class (161 variation pairs; pairs with fewer than 24 shared onsets are skipped). Note that these lines are extracted from staves, not from separated voices. The falling chain of thirds was defined after V12 had been inspected: four consecutive melodic intervals that are, in diatonic size class, step up, third down, step up, third down (a step = 1–2 semitones, a third = 3–4), counted at every starting note of the highest and lowest line of each staff, so overlapping windows are counted separately, and a single-line staff is counted twice (as its own highest and lowest line). We therefore report two units: line windows, and distinct staff-and-onset positions. Interval sizes are classified by semitones, an approximation to notated steps and thirds. Fugue entries were located by the first seven notes of the theme with their exact rhythm, at any transposition.

**Code.** `make_clean_midi.py` (data), `bwv582_analysis.py` (features, segmentation, Bayesian comparison, order, information content, harmony, fugue), `bwv582_ending.py` (the ending, split into material and order), `bwv582_beyond.py` (counterpoint, the golden-section argument, intensity), `bwv582_sensitivity.py` (the sensitivity analyses of Sections 3, 4 and 6) and `make_figures.py` reproduce every number and figure; the random seed is 1981.

## 3. Result 1: proportion receives little support as a model of the texture

**Bar level.** With eight segments the boundaries fall after bars 7, 31, 87, 136, 144, 168 and 220; none falls at a golden-section point. Across 24 combinations of segment count and framework, one beats chance at *p* < 0.05 — integer ratios with twelve segments (6 of 15 targets hit, 2.74 expected, *p* = 0.016). With 24 tests at least one such result is expected by chance (with Bonferroni correction the threshold is 0.05/24 = 0.0021), and the result does not recur at other segment counts. We report it as an exploratory observation, not as evidence for integer ratios.

**Variation level.** Table 1 gives the median log Bayes factor of each framework against free segmentation, with its range over the 27 settings (Figure 2; the full table and the distribution of ranks are in `framework_evidence_summary.csv` and `framework_rank_distribution.csv`).

| Framework | Median log BF | Range over 27 settings | Times ranked first |
|---|---|---|---|
| Stockmeier 1986, 13 groups | +0.11 | −22.04 to +2.36 | 6 |
| Mirror-symmetric (any symmetric boundary set) | +0.11 | −7.14 to +3.07 | 7 |
| Free segmentation (reference) | 0 | — | 5 |
| Radulescu 1980, 6 sections | −1.47 | −37.04 to +2.79 | 0 |
| Golden section, nested (3, 5, 8, 13, 16, 18) | −2.48 | −30.67 to +1.22 | 0 |
| Groups of five | −3.52 | −33.59 to +3.72 | 9 |
| Vogelsänger 1972, 2-3-3-4-3-3-2 | −5.55 | −45.67 to +1.21 | 0 |
| Wolff 1969, 2-3-4-2-4-3-2 | −9.67 | −48.40 to +0.30 | 0 |
| Williams 1996, V12 / interlude / last two | −11.75 | −43.07 to −1.10 | 0 |
| Alain, seven groups of three | −14.38 | −54.81 to −0.68 | 0 |
| No boundaries | −18.24 | −36.30 to −5.02 | 0 |
| Linear growth | −19.12 | −35.96 to −1.53 | 0 |
| Golden section, single boundary before V13 (13/21) | −22.77 | −42.69 to −3.37 | 0 |
| Golden section, single boundary before V12 | −23.43 | −41.98 to −2.96 | 0 |

*Table 1. Selected frameworks out of 21.*

The two single golden-section boundaries are the lowest of all 21 frameworks in median. Their log Bayes factor against free segmentation is negative in all 27 settings. Against drawing no boundary at all, they are worse in median but not in every setting: each falls below "no boundaries" in 15 of the 27 settings (median difference −0.24 and −0.35). The nested golden-section framework, which allows several boundaries, fares much better (−2.48) and should not be confused with them; it ranks below free segmentation because most of its boundary sets do not fit. At the top, Stockmeier's grouping, the mirror-symmetric family and free segmentation lie within 0.11 of each other and cannot be told apart; Stockmeier's twelve boundaries are fine-grained enough to behave much like a free segmentation. "Groups of five" ranks first in nine settings but has a low median, so its standing depends on the prior. **Sensitivity.** With a prior uniform over the number of boundaries, the leading group is unchanged (Stockmeier +0.26, mirror-symmetric +0.20, free segmentation 0), and the single golden-section boundaries remain lowest (−21.9 and −23.1). With whitened principal components, absolute values shrink, as expected once double-counting is removed; Stockmeier's grouping leads (+0.70; +1.00 with the count-uniform prior), Vogelsänger's rises to second (+0.19; +0.92), and the mirror-symmetric family and free segmentation follow. The single golden-section boundaries remain below free segmentation in all 27 settings and below "no boundaries" in 18 of 27, with median rank 18–19 of the 20 models in the sensitivity grid (`sens_bayes_summary.csv`; the one framework of the main analysis not repeated there is "theme placement + trend", which ranks in the middle of the main table). The +0.11 of the mirror-symmetric family is not positive evidence against free segmentation; what is robust is the bottom of the table, not the order at its top. These are statements about the measured texture only. They say nothing about whether a proportion might organise properties not measured here, such as harmony, key or rhetoric.

{{FIG:fig2_en}}

**The "special variation" argument.** The golden-section claim rests less on segmentation than on a single observation: a remarkable variation lies at the golden section. Two facts make this observation uninformative (Figure 5a). First, the golden section can be computed in several defensible ways — over 21 statements, 20 variations, or 168 or 169 bars; from the start or from the end; rounding or truncating — and these point to V7, V8, V12 or V13. Second, of thirteen measured features, eight of the twenty variations are the unique maximum or minimum of at least one (V1, V2, V3, V12, V15, V16, V17, V20). If the twenty variations were arranged at random, at least one of the four golden-section positions would hold such a variation with probability 1 − C(12, 4)/C(20, 4) = 0.898. If instead the variations are shuffled only within the blocks of the theme's placement, the probability is 1 − (21/45)·(1/3) = 0.844 (V1–V10 contain three such variations and two candidate positions; V11–V13 one and two). Under both nulls the argument succeeds with high probability. Both probabilities condition on the eight variations labelled extreme in the observed order: one of the thirteen features, information content, depends on the order in which the piece is heard, and neither it nor the extreme labels is recomputed after permutation. Both calculations fix the candidate positions and the thirteen features in advance; they do not measure the further freedom of an analyst who chooses the counting convention or the feature after seeing the score, which can only raise the chance of success.

V12 is indeed singular: it has the lowest mean pitch, the most pedal onsets (56) and the most pedal sixteenths (40). But it is not, as claimed, the only variation with pedal sixteenths: V5 (12) and V9 (21) also have them, as the printed score confirms (V9, bars 73–79).

## 4. Result 2: the theme's journey and the exchange of roles

The movement of the theme between staves is well known; our contribution is to quantify what happens when it moves. The theme lies in the pedal in V0–V10, in the right hand in V11–V13, in the left hand in V14–V15, and in the pedal again in V16–V20 (Figure 1). In the fugue its first half is heard ten times with exact rhythm and intervals (right hand at bars 169, 174, 192, 246 and 272; left hand at 186 and 234; pedal at 181, 221 and 256). All ten are among the twelve entries listed in an earlier structural table (Liao 2015, [OhioLINK ETD ucin1427983542](https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=ucin1427983542&disposition=inline) [not read in full]); the remaining two (bars 198 and 209) are presumably varied entries.

**V11: invertible counterpoint.** The move to the top voice is made without new material. In V11 the theme stands two octaves above its pedal position in V10 at all fourteen notes, and the bass line of V11 (the lowest left-hand note of each onset) is the sixteenth-note line of V10 (the lowest right-hand note of each onset) transposed down: of the 50 bass notes of V11, all fall on onsets of the V10 line and 48 lie exactly an octave below it (Figure 5b). The two exceptions are the cadence of the variation, bar 95 beat 3 and bar 96 beat 1, where the bass of V11 takes G and E♭ instead of the transposed line. Among all 161 pairs of variations compared in this way, V10–V11 has the highest pitch-class agreement (0.96); the next is 0.78, and the 95th percentile is 0.50. Invertible counterpoint in V10–V11 has been noted before (Paech 2010; Kobayashi 1995, as summarised by Paech); the measurement adds its exactness and the fact that nothing comparable happens elsewhere in the passacaglia. (The comparison uses staff lines, not separated voices; Figure 5b and the score, bars 81–96 (Figure S1), show that here the extracted lines coincide with the voices.)

**V12: a new figure in imitation.** V12 keeps the theme on top and builds something new beneath it. Its pedal line is a falling chain of thirds — step up, third down, repeated. This figure, defined after V12 had been inspected, occurs in V12 at 40 distinct staff-and-onset positions (right hand 11, left hand 15, pedal 14; 72 line windows when the highest and lowest line of each staff are counted separately) and at none in any other statement, although V6–V10 are full of sixteenth notes. The pedal is silent for most of V11, apart from a pickup (A♭, an eighth note) at the end of bar 96, and begins the descending-thirds figure at bar 97, beat 1; the right hand takes it up at bar 98, beat 1.5, and the left hand at bar 98, beat 3.5 (score, bars 97–99). The pedal line itself is not borrowed from another variation: its best pitch-class agreement with any line of any other variation is 0.40, below the 95th percentile. Whether other variations also own figures that appear nowhere else has not been tested systematically, and is likely: the claim is that this figure is unique, not that only V12 has a unique figure.

**The bass under the theme.** Under the theme in V11 and V12 the lowest note never coincides with the theme note (0 of 14 in each; V13: 4 of 14). The theme lies a sixth above the bass at 9 of 14 positions in both variations, and a third above at 5 (V11) and 4 (V12) (Figure 3). The chord roots differ from the most frequent root of the pedal variations at 3 (V11) and 5 (V12) of 14 positions; the pedal variations differ among themselves by 1–10 positions (mean 4.6). The differences in chord roots therefore remain within the range observed among the pedal variations; the bass is new, while the harmonic plan stays within its usual variation. With strict simultaneity (no tolerance after the beat) every one of these counts is unchanged (pedal variations: 1–10, mean 4.5).

{{FIG:fig5_en}}

Taken together, V11 and V12 show two ways of building the three lower voices under a theme that has become a melody: first by exchanging two existing voices, then by imitating a new figure through all three. Moving the theme up frees the lower register for counterpoint — a reason for the move that the score itself makes audible.

## 5. Result 3: an order designed for continuity, and intensity with late peaks

**Order.** The actual order of the variations is smoother than random orders (Table 2, Figure 4). The smoothness lies in the first half: among V1–V10, *p* = 0.0006. In V11–V13 the opposite holds: of the three distinct sums of the six possible orders, Bach's order (and its reverse, which has the same sum) gives the most contrasting succession. The order of V16–V20 is unremarkable.

| Comparison | Actual | Mean of random orders | *p* = (*b*+1)/(*B*+1) |
|---|---|---|---|
| All variations, free shuffle (*B* = 20,000) | 50.5 | 68.0 | 0.0001 |
| Within blocks of equal theme placement (*B* = 20,000) | 50.5 | 60.1 | 0.013 |
| V1–V10 only (*B* = 5,000) | 15.2 | 24.9 | 0.0006 |
| V11–V13 only (all 6 orders) | 7.4 | 5.8 | largest of 3 distinct sums |
| V16–V20 only (*B* = 5,000) | 18.4 | 16.8 | 0.72 |

*Table 2. Summed distance between consecutive variations. Nulls permute the variations; they do not preserve harmonic or voice-leading connections.*

{{FIG:fig3_en}}

**Intensity.** An intensity index — the mean *z*-score of notes, onsets, sounding notes and span per variation — is a summary of textural density, not of loudness or tension. It has local peaks (variations above zero and higher than both neighbours; V1 and V20, which have one neighbour, are compared with that neighbour only) at V4 (0.14), V8 (0.65), V12 (0.69), V17 (1.29) and V20 (1.10) (Figure 5a), and each of V8, V12 and V17 is followed by a thinner variation (V11, −0.86; V14, −0.45). Because the four features are correlated (notes and onsets, *r* = 0.65), we recomputed the index leaving out each feature in turn and as the first principal component (46% of the variance). Peaks at V8, V12 and V17 appear in all six versions, and the highest value lies at V17 in five versions and at V20 in one; the relative height of V8 and V12, and the minor peaks at V4, V6 and V15, depend on the version. The robust statement is therefore that the largest peaks of density come late (V17, V20), consistent with Kobayashi's principle of growth; V12 is a local peak, not the climax of the passacaglia. The peak rule was chosen after inspecting the curve, so this result too is exploratory.

{{FIG:fig6_en}}

## 6. Result 4: the ending is the most predictable material

The last variation, V20, has the highest mean number of simultaneously sounding note events (5.03), the most of any variation; in notes per bar (29.9) it is second to V17 (30.5). Under the information-content model it is also the most predictable: 2.78 bits per event (per note of the three extracted lines), the lowest of all variations (Figure 6).

| Long-term weight *w* | Random orders | V20 (bits/event) | Mean of the last variation in random orders | *p* |
|---|---|---|---|---|
| 0 (piece only) | free | 2.70 | 4.73 | 0.012 |
| 0 (piece only) | within blocks | 2.70 | 4.16 | 0.043 |
| 0.25 | free | 2.64 | 4.63 | 0.012 |
| 0.25 | within blocks | 2.64 | 4.14 | 0.043 |
| 0.50 | free | 2.78 | 4.85 | 0.013 |
| 0.50 | within blocks | 2.78 | 4.41 | 0.043 |
| 0.75 | free | 3.08 | 5.33 | 0.013 |
| 0.75 | within blocks | 3.08 | 4.94 | 0.043 |

*Table 3. Information content of the final variation (B = 2,000 random orders each; the model is re-run for each order).*

{{FIG:fig4_en}}

The result holds without the chorale corpus (*w* = 0), so it does not depend on training the long-term model on vocal melodies; a corpus of organ music would be a better long-term model and remains to be tried.

**Boundary coding.** With the continuous encoding (Section 2), V20 is still the most predictable variation (2.76 bits at *w* = 0.5, 2.70 at *w* = 0; next V10, 2.93 and 3.01), and its placement last is still unusual among unrestricted orders (*p* = 0.021 and 0.030). Among orders that keep the theme's placement blocks, however, it is not (*p* = 0.15 and 0.19): with continuous coding the other variations of the last block, which can also end such an order, come close enough to V20. The robust statement is therefore that V20 is the most predictable material of the passacaglia under every coding tried; that it stands last is unusual relative to free orders, and only under variation-wise coding relative to orders that keep the blocks (`sens_ic_continuous.csv`).

The low information content appears primarily associated with the material under the tested model, although coding and order affect the result. Averaged over the trial orders in which it was placed last (200 per variation), V20's information content is 2.80 bits, the lowest of the twenty variations (next: V10, 3.12; mean of all, 4.79). With V20 fixed last and the others shuffled, 22% of orders make the ending as predictable as Bach's; among the 24 orders of V16–V19, Bach's ranks seventh (range 2.75–2.81 bits). What can be said, then, is that Bach closes with the material that is most predictable under the model — something a random order does one time in twenty. We report this as a description, not as strong evidence, and it says nothing directly about intention or about a listener's surprise. The total information content of the piece is not unusual for its order (11–63% of random orders are as low or lower, depending on *w* and the null).

The pedal theme becomes predictable early: its information content falls from 1.54 bits per event in V1 to 1.04 and 0.98 in V2 and V3.

## 7. Discussion

**Symmetry or growth?** The two camps of the literature look at different layers. As groups of texture, the variations fit a symmetric plan at least as well as any other framework tested, though not better than an unconstrained segmentation. As a process, the piece grows: the first half is ordered smoothly, the largest peaks of density come late, and the last variation has both the highest mean number of simultaneously sounding notes and the lowest information content per event. Both readings can hold at once — symmetric in its groups, directed in its flow — but with one piece and twenty variations neither is established by these data.

**Why move the theme up?** The data suggest four reasons, in decreasing order of support. (1) Counterpoint: V11 shows that the same two voices can be stacked either way, and V12 uses the freed lower register for a new imitative figure. (2) Information: under the model, the pedal theme is predictable after two or three statements; as a melody on top it is heard in a new role. (3) Dramaturgy: after V12 the texture thins (V13–V16), so that the return of the theme to the pedal begins a new, larger wave. (4) Proportion: V11 begins the second half of the twenty variations — a fact we note only to set aside, since it is the same kind of after-the-fact proportion this paper has found unconvincing.

**What the golden section explains.** Measured with the same yardstick as its alternatives, a golden-section boundary receives little support as a model of the measured texture, and the "special variation" argument would succeed for most arrangements of the same variations. V12 is special for reasons that can be named — a figure found nowhere else, the return of the pedal near the end of V11, after a prolonged rest, imitation in three staves — and none of them depends on where V12 falls. Whether proportion organises properties not measured here is outside the scope of this study.

**Limitations.** The analysis rests on one encoding of one edition, made by one person; we used the notated staves compiled from its source, but transcription errors in the encoding itself may remain. Voices are not separated: lines are extracted from staves. The information-content model follows staff lines, not voices; its long-term component was trained on chorale melodies, and the result was checked without it but not with an organ corpus. Chord roots come from music21's approximation. The low support for single golden-section boundaries is a statement about the features and models used here; principal components remove correlation but do not guarantee conditional independence. Several analyses (the thirds figure, the intensity index and its peak rule, the counterpoint scan) were devised after seeing the data; they are exploratory. The information-content model encodes each variation separately; with a continuous encoding the ending result weakens against orders that keep the theme's blocks. Twenty variations give every test little power, and nothing here can establish Bach's intentions — only what the structure does. Several sources are cited from their abstracts or from Paech's summary and remain to be read in full.

**Next steps.** The same measurements can be applied to the ostinato works copied with BWV 582 in the Andreas-Bach-Buch — Buxtehude's BuxWV 159–161 and Pachelbel's Ciacona in D minor — to ask which of these properties are Bach's and which belong to the genre, and to test the exploratory results on material not used to devise them.

## 8. Conclusion

In the measured texture of BWV 582, single golden-section boundaries receive little support; this says nothing about proportions in properties not measured here. What the measurements do show is what the piece does with its theme: it lays the theme down as a foundation, lifts it into a melody by exchanging voices, builds new counterpoint beneath it, places its largest peaks of density late, and ends with the variation that has the highest mean number of simultaneously sounding notes and the lowest information content per event under the tested encodings.

## Appendix A. Theme location {.newpage}

Share of the fourteen theme pitch classes found at their metrical positions in the staff assigned the theme (`theme_location.csv`).

| Statement | Staff | Theme notes found |
|---|---|---|
| V0 | pedal | 14/14 |
| V1 | pedal | 14/14 |
| V2 | pedal | 14/14 |
| V3 | pedal | 14/14 |
| V4 | pedal | 14/14 |
| V5 | pedal | 8/14 |
| V6 | pedal | 14/14 |
| V7 | pedal | 14/14 |
| V8 | pedal | 14/14 |
| V9 | pedal | 14/14 |
| V10 | pedal | 14/14 |
| V11 | right hand | 14/14 |
| V12 | right hand | 14/14 |
| V13 | right hand | 12/14 |
| V14 | left hand | 14/14 |
| V15 | left hand | 9/14 |
| V16 | pedal | 14/14 |
| V17 | pedal | 14/14 |
| V18 | pedal | 8/14 |
| V19 | pedal | 14/14 |
| V20 | pedal | 14/14 |

## Appendix B. Score excerpt

{{FIG:figS1_en}}

## Data and code availability

All scripts, the derived data (`bwv582_out/`), the figures, the LilyPond source used (Mutopia Project, piece 741, "Mutopia-2006/04/21-741"; SHA-256 eb46715f…5a8c), and the generated MIDI are released in a public repository with the paper; the README gives the full hashes and the software versions used (Python 3.13, NumPy 2.5, pandas 3.0, SciPy 1.18, Matplotlib 3.11, music21 10.5, LilyPond 2.25.12). The Mutopia source is in the public domain. Licences: code under the MIT licence; derived data, figures and text under CC BY 4.0 (licence files in the package). The chorale corpus is not redistributed: the analysis script builds its cache (derived interval and duration symbols of 371 chorale soprano lines) from the music21 corpus on first run, and the README gives the hash of the cache used here. Repository: https://github.com/moriken-chiba/bwv582-passacaglia (release v1.1).

## Author contributions and use of AI

Ken Mori conceived the study, chose its questions and checked the musical readings against the score; he is responsible for the content. The analyses, code, figures and draft text were produced with a generative AI system (Claude, Anthropic) under his direction. The draft was revised in response to six rounds of informal mock review by another AI system (ChatGPT); these were not peer review.

## References

- Cleary, J. G., & Witten, I. H. (1984). Data compression using adaptive coding and partial string matching. *IEEE Transactions on Communications*. https://doi.org/10.1109/tcom.1984.1096090 [not read in full]
- Conklin, D., & Witten, I. H. (1995). Multiple viewpoint systems for music prediction. *Journal of New Music Research*. https://doi.org/10.1080/09298219508570672 [not read in full]
- Huron, D. (2006). *Sweet Anticipation: Music and the Psychology of Expectation*. MIT Press. https://doi.org/10.7551/mitpress/6575.001.0001 [not read in full]
- Kobayashi, Y. (1995). The variation principle in J. S. Bach's Passacaglia in C minor BWV 582. In D. R. Melamed (Ed.), *Bach Studies 2* (pp. 62–69). Cambridge University Press. [cited via Paech 2010]
- Liao, W.-C. (2015). *A Study of Musical Rhetoric in J. S. Bach's Organ Fugues BWV 546, 552.2, 577, and 582* (DMA dissertation). University of Cincinnati. OhioLINK ETD ucin1427983542. [not read in full]
- Mariottini, F. (2018). *The Passacaglia by Johann Sebastian Bach: Interpretation perspectives* (Master's thesis). Royal College of Music in Stockholm. https://www.diva-portal.org/smash/get/diva2:1258071/FULLTEXT01.pdf
- Melamed, D. R. (2021). 'Parallel proportions' in J. S. Bach's music. *Eighteenth-Century Music*, 18(1), 99–121. https://doi.org/10.1017/s1478570620000305 [not read in full]
- Paech, K. L. (2010). Pachelbels d-Moll-Ciacona als strukturelles Vorbild für eine Aemulatio – Zur Form der Passacaglia in c-Moll von J. S. Bach. *De musica disserenda*, 6(2), 23–34.
- Pearce, M. T. (2018). Statistical learning and probabilistic prediction in music cognition. *Annals of the New York Academy of Sciences*. https://doi.org/10.1111/nyas.13654 [not read in full]
- Pearce, M. T., & Wiggins, G. A. (2004). Improved methods for statistical modelling of monophonic music. *Journal of New Music Research*. https://doi.org/10.1080/0929821052000343840 [not read in full]
- Radulescu, M. (1980). On the form of Johann Sebastian Bach's Passacaglia in C minor. *Organ Yearbook*, 11, 95–103. [cited via Paech 2010]
- Stockmeier, W. (1986). Johann Sebastian Bach: Passacaglia c-Moll für Orgel BWV 582. In S. Helms & H. Hopf (Eds.), *Werkanalyse in Beispielen* (pp. 35–45). Bosse. [cited via Paech 2010]
- Tatlow, R. (2015). *Bach's Numbers: Compositional Proportion and Significance*. Cambridge University Press. https://doi.org/10.1017/cbo9781316105061 [not read in full]
- Vogelsänger, S. (1972). Zur Architektonik der Passacaglia J. S. Bachs. *Die Musikforschung*, 25, 40–50. [cited via Paech 2010]
- Williams, P. (1996). *Johann Sebastian Bachs Orgelwerke 1*. Schott. [cited via Paech 2010]
- Wolff, C. (1969). Die Architektur von Bachs Passacaglia. *Acta Organologica*, 3, 183–194. [cited via Paech 2010]
