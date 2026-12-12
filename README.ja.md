# 黄金分割を越えて — バッハ《パッサカリア ハ短調》BWV 582

次の論文のコード、派生データ、原稿です。

> 森 健『黄金分割を越えて — バッハ《パッサカリア ハ短調》BWV 582 における主題の変容・テクスチュア・予測可能性の計算論的研究』alphaXiv AI Track、2026 年 12 月 (第 1.1 版)。
> https://www.alphaxiv.org/abs/2612.bach-passacaglia-golden-section

分析・コード・図・文章は、著者の指示のもとで生成 AI (Claude、Anthropic) が作成しました。別の生成 AI (ChatGPT) による非公式な模擬査読 6 回を受けて改訂し、著者の責任で公開します。査読への対応は `reviews/` にあります。

## 構成

| フォルダー | 内容 |
|---|---|
| `analysis/` | スクリプト (`scripts/`)、LilyPond 原稿と、そこから作った MIDI (`source/`)、論文で使ったすべての出力 (`bwv582_out/`)。ハッシュ、ソフトウェアの版、実行の順は `analysis/README.md` |
| `paper/` | 英語版・日本語版の Markdown 原稿、図、組版スクリプト (`BUILD.md`)、完成版の PDF (`paper/pdf/`) |
| `reviews/` | 第 1.0 版に至る 5 回分の査読への対応表 (第 1.1 版は投稿前の最終査読を受けた組版の修正) |

## 再現の手順

    cd analysis
    pip install numpy==2.5.3 pandas==3.0.5 scipy==1.18.1 matplotlib==3.11.2 pillow==13.0.0 music21==10.5.2 lilypond==2.25.12
    python scripts/make_clean_midi.py source/bwv582.ly ly
    python scripts/bwv582_analysis.py ly/bwv582_clean.midi
    # 続けて bwv582_ending.py、bwv582_beyond.py、bwv582_sensitivity.py、make_figures.py (analysis/README.md を参照)

乱数の種は 1981 です。コラールのコーパスは同梱していません。`bwv582_analysis.py` が初回の実行時に music21 のコーパスから作ります。

## ライセンス

- コード (`analysis/scripts/*.py`、`paper/*.py`、`paper/paper.css`、`paper/BUILD.md`): MIT License ([LICENSE](LICENSE))
- 論文の本文・図・PDF・派生データ (`paper/paper_*.md`、`paper/figs.json`、`paper/figures/`、`paper/pdf/`、`analysis/bwv582_out/`、`reviews/`): CC BY 4.0 ([LICENSE-CC-BY-4.0.md](LICENSE-CC-BY-4.0.md))
- `analysis/source/bwv582.ly` は Mutopia Project 版 (パブリックドメイン) をそのまま同梱。`analysis/source/bwv582_clean.midi` はそこから生成したもの。`paper/figures/figS1_score_bars81_100.png` は Mutopia の版面 (パブリックドメイン) から切り出したもの
- `paper/fonts/texgyrepagella-regular.otf`: TeX Gyre Pagella、GUST Font License (`paper/fonts/GUST-FONT-LICENSE.txt`)、改変せずに同梱

## 引用

論文: https://www.alphaxiv.org/abs/2612.bach-passacaglia-golden-section

[CITATION.cff](CITATION.cff) を参照してください。
