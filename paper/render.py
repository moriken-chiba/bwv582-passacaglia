"""HTML (Paged.js) を PDF にする。使い方: python3 render.py <入力.html> <出力.pdf>
Chrome の場所は環境変数 CHROME (既定: Playwright 同梱の Chromium)"""
import asyncio, sys, os, pathlib
from playwright.async_api import async_playwright
async def main(src, dst):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--allow-file-access-from-files','--no-sandbox'])
        pg = await b.new_page()
        msgs=[]
        pg.on('console', lambda m: msgs.append(m.text))
        await pg.goto(pathlib.Path(src).resolve().as_uri())
        await pg.wait_for_function('window.__done===true', timeout=180000)
        # 第 1 章から 1 で始まる通し番号を、本文のすべてのページの下の番号に書く。
        # (Paged.js の counter-reset は、その要素のあるページにしか効かないため)
        await pg.evaluate("""() => {
          const pages=[...document.querySelectorAll('.pagedjs_page')];
          const ch=document.getElementById('ch1'); if(!ch) return;
          const i0=pages.indexOf(ch.closest('.pagedjs_page'));
          pages.forEach((p,i)=>{ if(i<i0) return;
            const m=p.querySelector('.pagedjs_margin-bottom-center .pagedjs_margin-content');
            if(m) m.setAttribute('data-pno', String(i-i0+1)); });
          const st=document.createElement('style');
          st.textContent='.pagedjs_margin-content[data-pno]::after{content:attr(data-pno) !important}';
          document.head.appendChild(st);
        }""")
        n = await pg.evaluate('document.querySelectorAll(".pagedjs_page").length')
        await pg.pdf(path=dst, prefer_css_page_size=True, print_background=True)
        await b.close()
        print('pages', n); [print('console:',m) for m in msgs[:15]]
asyncio.run(main(sys.argv[1], sys.argv[2]))
