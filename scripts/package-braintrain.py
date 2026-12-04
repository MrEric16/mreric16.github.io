#!/usr/bin/env python3
"""Copies Brain Train and only the files it uses into a clean folder (for its own repo/host). usage: package-braintrain.py <outdir>"""
import os, shutil, sys, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = sys.argv[1]
os.makedirs(out, exist_ok=True)
files = ['braintrain.html', 'bt-core.js', 'bt-nav.js'] + sorted(glob.glob(os.path.join(R, 'bt-*.html')))
dirs = ['fonts', 'img/cards', 'lib/pdfjs', 'lib/hanzi', 'data/games', 'data/vocab', 'data/writing', 'data/lang', 'data/grammar', 'data/reading', 'data/listening-pool']
extra = ['lib/stroke-trace.js', 'data/globe-factfile.json', 'data/globe-water-features.json', 'data/globe-countries.json', 'data/globe-countries.geo.json',
         'books/grammar-exercise-book.pdf', 'books/academic-vocabulary-book1.pdf', 'books/academic-vocabulary-book2.pdf']
def cp(rel):
    s = os.path.join(R, rel); d = os.path.join(out, rel); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(s, d)
for f in files: cp(os.path.relpath(f, R))
for f in extra: cp(f)
for d in dirs: shutil.copytree(os.path.join(R, d), os.path.join(out, d), dirs_exist_ok=True)
shutil.copy2(os.path.join(R, 'braintrain.html'), os.path.join(out, 'index.html'))
open(os.path.join(out, 'robots.txt'), 'w').write('User-agent: *\nDisallow: /\n')
print('packaged to', out)
