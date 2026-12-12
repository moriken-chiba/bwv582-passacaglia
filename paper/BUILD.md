# Building the PDFs (alphaXiv version)

## Requirements
- Python 3.13, playwright (`pip install playwright`, then `playwright install chromium`, or set CHROME to a Chrome binary)
- pandoc 3.1.3
- Node packages in this folder: `npm install pagedjs@0.4.3 @fontsource/source-serif-4@5.3.2 @fontsource/inter@5.3.1 @fontsource/jetbrains-mono@5.3.1`
- Fonts: Noto Serif CJK JP and Noto Sans CJK JP (installed in the OS). ♯ ♭ use TeX Gyre Pagella from `fonts/` (GUST Font License).
- Figures in `figures/` are produced by `../analysis/scripts/make_figures.py` (Figure S1 is cropped from the Mutopia PDF).

## Steps
    python3 figs.py                                    # figure captions -> figs.json
    python3 build_paper.py paper_en.md paper_en.html en "Mori · Beyond the Golden Section"
    python3 render.py paper_en.html paper_en.pdf
    python3 build_paper.py paper_ja.md paper_ja.html ja "森 健 · 黄金分割を越えて"
    python3 render.py paper_ja.html paper_ja.pdf

Set NODE_MODULES if node_modules is elsewhere, and CHROME to choose the browser.
