"""alphaXiv 投稿版の HTML を作る。使い方: python3 build_paper.py <原稿.md> <出力.html> <ja|en> <柱の文字列>
node_modules の場所は環境変数 NODE_MODULES (既定: このスクリプトと同じフォルダーの node_modules)"""
import sys,re,json,subprocess,pathlib,os
HERE=pathlib.Path(__file__).resolve().parent
NM=pathlib.Path(os.environ.get('NODE_MODULES',HERE/'node_modules')).resolve()
src,out,lang,rh=sys.argv[1:5]
md=open(src).read()
figs=json.load(open(HERE/'figs.json'))
for k,v in figs.items(): md=md.replace('{{FIG:%s}}'%k,v)
r=subprocess.run(['pandoc','-f','markdown-auto_identifiers'+('+east_asian_line_breaks' if lang=='ja' else ''),'-t','html5','--mathml','--wrap=none'],input=md,capture_output=True,text=True)
if r.returncode: sys.exit(r.stderr)
body=r.stdout
# 表の見出しは "表 1 ..." / "Table 1. ..." の形でそのまま
fonts=str(NM/'@fontsource')
def ff(fam,file,w,style='normal'):
    return f"@font-face{{font-family:'{fam}';src:url('file://{fonts}/{file}') format('woff2');font-weight:{w};font-style:{style};unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+2013-2014,U+2018-201E,U+2022,U+2032;}}"
fc='\n'.join([f"@font-face{{font-family:'Acc';src:url('{(HERE/'fonts'/'texgyrepagella-regular.otf').as_uri()}') format('opentype');unicode-range:U+266D-266F;}}",ff('SrcSerif','source-serif-4/files/source-serif-4-latin-400-normal.woff2',400),ff('SrcSerif','source-serif-4/files/source-serif-4-latin-400-italic.woff2',400,'italic'),
 ff('SrcSerif','source-serif-4/files/source-serif-4-latin-600-normal.woff2',600),ff('SrcSerif','source-serif-4/files/source-serif-4-latin-700-normal.woff2',700),
 ff('InterL','inter/files/inter-latin-400-normal.woff2',400),ff('InterL','inter/files/inter-latin-500-normal.woff2',500),ff('InterL','inter/files/inter-latin-600-normal.woff2',600),ff('InterL','inter/files/inter-latin-700-normal.woff2',700),
 f"@font-face{{font-family:'JBMono';src:url('file://{fonts}/jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2') format('woff2');}}"])
css=open(HERE/'paper.css').read().replace("--rh:''",f"--rh:'{rh}'")
m=re.search(r"<h1 class=.ptitle.>(.*?)</h1>",md); title=m.group(1)
doc=f'''<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{title}</title><style>{fc}
{css}</style><script>window.PagedConfig={{auto:true,after:()=>{{window.__done=true}}}};</script>
<script src="file://{NM}/pagedjs/dist/paged.polyfill.js"></script></head><body class="{lang}">{body}</body></html>'''
pathlib.Path(out).resolve().write_text(doc,encoding='utf-8'); print('ok',len(doc))
