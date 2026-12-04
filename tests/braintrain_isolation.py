# Brain Train isolation check: every page loads, no errors, no links or requests back to the main app. Needs a local server on :8123.
from playwright.sync_api import sync_playwright
import re,sys
import os
B=os.environ.get('BASE','http://localhost:8123/')
pages=['braintrain.html#study','braintrain.html#grammar-hub','braintrain.html#vocab-hub','braintrain.html#word-match','braintrain.html#irregular-verbs','braintrain.html#irregular-verbs/common','braintrain.html#irregular-verbs/practice','braintrain.html#synonym-match-game','braintrain.html#antonym-match-game','braintrain.html#idiom-match-game','braintrain.html#mock-timer']+['braintrain.html#play','braintrain.html#arcade/chess','braintrain.html#bt-checkers','braintrain.html#bt-connect4','braintrain.html#bt-corners']+['braintrain.html#'+g for g in 'flag-game capital-game wordle-game anagram-game odd-one-out-game hangman-game higher-lower-game true-false-game xword-game alias-game currency-game language-game phrase-lang-game nerdle-game memory-game silhouette-game mastermind-game lightsout-game hanoi-game 2048-game tetris-game minesweeper-game sudoku-game solitaire-game durak-game battleship-game'.split()]+['bt-%s.html'%n for n in 'connections spellingbee globe grammar vocabulary book collocations wordforms reading listening speaking languages writing-hub writing writing-band9 writing-models amendments'.split()]
with sync_playwright() as p:
    b=p.chromium.launch()
    for u in pages:
        pg=b.new_page(viewport={'width':430,'height':900})
        errs=[];reqs=set();bad=[]
        pg.on('pageerror',lambda e:errs.append(str(e)[:140]))
        pg.on('console',lambda m:errs.append('console:'+m.text[:140]) if m.type=='error' and 'TUNNEL' not in m.text else None)
        pg.on('request',lambda r:reqs.add(r.url.replace(B,'')[:60]) if r.url.startswith(B) else None)
        pg.on('response',lambda r:bad.append((r.status,r.url.replace(B,'')[:70])) if r.url.startswith(B) and r.status>=400 else None)
        pg.goto(B+u);pg.wait_for_timeout(1800)
        hrefs=pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))")
        leaks=[h for h in hrefs if re.search(r'(^|/)index\.html|geography|safina|^(grammar|vocabulary|book|reading|listening|speaking|languages|writing[a-z0-9-]*|amendments|collocations|wordforms|connections|spellingbee|globe|board)\.html',h)]
        ext=[h for h in hrefs if re.match(r'(https?:|//)',h)]
        main=[r for r in reqs if re.search(r'presence|navbar|backnav|lounge-core|me-theme|index\.html|theme-pages|contrast',r)]
        print(('OK  ' if not errs and not bad and not leaks and not main else 'BAD ')+u, '| errs',errs[:3],'| 4xx',bad[:3],'| leakhrefs',leaks[:4],'| mainreq',main, '| external',sorted(set(ext))[:3])
        pg.close()
