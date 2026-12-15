#!/usr/bin/env python3
"""Writes scripts/grammar/verb_forms.json: every word used in the direct/reported answer keys that can be a verb form
(lemminflect). hash_keys.js uses it to accept answers cut off at the verb."""
import json, glob, re, os
from lemminflect import getAllLemmas
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
words = set()
for f in glob.glob(os.path.join(root, '_src/grammar/drs-*.json')):
    d = json.load(open(f))
    for lv in d['levels'].values():
        for it in lv:
            for g in it['a']:
                for v in g:
                    for w in re.findall(r"[a-z']+", v.lower()): words.add(w)
verbs = sorted(w for w in words if 'VERB' in getAllLemmas(w))
json.dump(verbs, open(os.path.join(root, 'scripts/grammar/verb_forms.json'), 'w'))
print(len(words), 'words,', len(verbs), 'verb forms')
