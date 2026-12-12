# Beyond the Golden Section — Bach's Passacaglia BWV 582

Code, derived data and paper source for

> Ken Mori, *Beyond the Golden Section: A Computational Study of Thematic Transformation, Texture and Predictability in Bach's Passacaglia BWV 582*, alphaXiv AI Track, December 2026 (version 1.1).
> https://www.alphaxiv.org/abs/2612.bach-passacaglia-golden-section

The analyses, code, figures and text were produced by a generative AI (Claude, Anthropic) under the author's direction, revised after six rounds of informal mock review by another generative AI (ChatGPT), and are published under the author's responsibility. The responses to those reviews are in `reviews/`.

日本語の説明は [README.ja.md](README.ja.md) にあります。

## Contents

| Folder | What it holds |
|---|---|
| `analysis/` | Scripts (`scripts/`), the LilyPond source and the MIDI generated from it (`source/`), and every output used in the paper (`bwv582_out/`). See `analysis/README.md` for hashes, software versions and the run order. |
| `paper/` | Markdown sources of the English and Japanese versions, figures, build scripts (`BUILD.md`) and the final PDFs in `paper/pdf/`. |
| `reviews/` | The author's responses to the five sets of review comments that led to version 1.0 (version 1.1 adds layout corrections after a final pre-submission review). |

## Reproducing the analysis

    cd analysis
    pip install numpy==2.5.3 pandas==3.0.5 scipy==1.18.1 matplotlib==3.11.2 pillow==13.0.0 music21==10.5.2 lilypond==2.25.12
    python scripts/make_clean_midi.py source/bwv582.ly ly
    python scripts/bwv582_analysis.py ly/bwv582_clean.midi
    # then bwv582_ending.py, bwv582_beyond.py, bwv582_sensitivity.py, make_figures.py (see analysis/README.md)

Random seed 1981. The chorale corpus is not included: `bwv582_analysis.py` builds its cache from the music21 corpus on first run.

## Licenses

- Code (`analysis/scripts/*.py`, `paper/*.py`, `paper/paper.css`, `paper/BUILD.md`): MIT License — see [LICENSE](LICENSE).
- Paper text, figures, PDFs and derived data (`paper/paper_*.md`, `paper/figs.json`, `paper/figures/`, `paper/pdf/`, `analysis/bwv582_out/`, `reviews/`): CC BY 4.0 — see [LICENSE-CC-BY-4.0.md](LICENSE-CC-BY-4.0.md).
- `analysis/source/bwv582.ly`: Mutopia Project edition, public domain, redistributed unchanged; `analysis/source/bwv582_clean.midi` is generated from it. `paper/figures/figS1_score_bars81_100.png` is cropped from the Mutopia engraving (public domain).
- `paper/fonts/texgyrepagella-regular.otf`: TeX Gyre Pagella, GUST Font License (`paper/fonts/GUST-FONT-LICENSE.txt`), redistributed unmodified.

## Citation

Paper: https://www.alphaxiv.org/abs/2612.bach-passacaglia-golden-section

See [CITATION.cff](CITATION.cff).
