"""図の HTML 断片 (英語・日本語の図注) を figs.json に書く。図そのものは figures/ の PNG (make_figures.py が作ったもの)。"""
import json
F = {
 'fig1': ('fig1_theme_journey.png',
   "Figure 1. The theme's journey. (a) The staff carrying the theme in each statement (V0–V20) and the ten exact fugue entries. (b) Notes starting in each bar.",
   "図 1　主題の旅。(a) 各提示 (V0〜V20) で主題を担う譜表と、フーガで主題が正確に現れる 10 か所。(b) 小節ごとの発音数。"),
 'fig2': ('fig2_framework_evidence.png',
   "Figure 2. Exact log Bayes factor of each framework against free segmentation. Dot: median over 27 settings; line: range over the settings, not a confidence interval.",
   "図 2　各枠組みの、自由な分割に対する対数ベイズ因子 (厳密計算)。点は 27 設定の中央値、線は設定間の範囲で、信頼区間ではない。"),
 'fig3': ('fig3_order.png',
   "Figure 4. Smoothness of the order of the variations: (a) all variations, shuffled within the blocks of the theme's placement; (b) V1–V10 shuffled; (c) all six orders of V11–V13.",
   "図 4　変奏の並びの滑らかさ。(a) 主題の配置が同じブロックの中で並べ替えた場合、(b) V1〜V10 を並べ替えた場合、(c) V11〜V13 の 6 通りの並び。"),
 'fig4': ('fig4_surprise.png',
   "Figure 6. Information content under the model (bits per event of the extracted lines). (a) By variation in Bach's order; (b) the last variation over 2,000 random orders. Model values, not measurements of listeners.",
   "図 6　モデルの情報量 (抽出した音列のイベントあたりのビット数)。(a) バッハの並びでの変奏ごとの値、(b) 2,000 通りの無作為な並びで最後に来た変奏の値。モデルの値であり、聴き手の測定ではない。"),
 'fig5': ('fig5_bass_under_theme.png',
   "Figure 3. Bass and chord root at the fourteen theme notes in V11 and V12, with the usual root of the pedal variations. Small numbers: interval of the theme note above the bass.",
   "図 3　V11・V12 で主題 14 音の下にある最低音と和音の根音、およびペダル変奏でふつう現れる根音。小さな数字は最低音から主題の音までの音程。"),
 'fig6': ('fig6_waves_and_inversion.png',
   "Figure 5. (a) Intensity index per variation; shaded: the positions to which golden-section counting conventions point. (b) V10's sixteenth-note line and V11's bass line raised an octave.",
   "図 5　(a) 変奏ごとの強さの指標。網掛けは、黄金分割の数え方の流儀が指しうる位置。(b) V10 の 16 分音符の線と、1 オクターブ上げた V11 の低音の線。"),
 'figS1': ('figS1_score_bars81_100.png',
   "Figure S1. Score, bars 81–100 (V10, V11 and the beginning of V12), from the Mutopia Project engraving (public domain).",
   "図 S1　楽譜 81〜100 小節 (V10、V11、V12 の冒頭)。Mutopia Project の版面 (パブリックドメイン) から。"),
}
out = {}
for k, (f, en, ja) in F.items():
    cls = ' class="score"' if k == 'figS1' else ''
    for lang, cap in (('en', en), ('ja', ja)):
        out[f'{k}_{lang}'] = f'<figure{cls}><img src="figures/{f}" alt=""><figcaption>{cap}</figcaption></figure>'
json.dump(out, open('figs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out))
