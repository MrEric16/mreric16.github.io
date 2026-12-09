"""Idempotent widening of grammar answer keys for objectively-correct alternatives.
Run: python3 scripts/grammar/widen_keys.py [--dry]. Skips drs-* (built by build_drs.py)."""
import json,glob,re,sys,os,collections
from lemminflect import getInflection
DRY='--dry' in sys.argv
ADV=r'(?:already|just|never|ever|still|not)'
cnt=collections.Counter()
def past(l):
    r=getInflection(l,'VBD'); return r[0] if r else None
def add(b,new,rule):
    low={y.lower() for y in b}; n=0
    for y in new:
        if y.lower() not in low: b.append(y); low.add(y.lower()); n+=1
    if n: cnt[rule]+=1
    return n
def verb_of(q,i):
    ms=list(re.finditer(r'___\s*\(([^)]*)\)',q))
    if i>=len(ms): return None
    return ms[i].group(1).split('/')[-1].strip().split()[-1] if ms[i].group(1).strip() else None
def before_blank(q,i):
    ms=list(re.finditer(r'___',q))
    if i>=len(ms): return ''
    return q[:ms[i].start()]
for f in sorted(glob.glob('data/grammar/*.json')):
    base=os.path.basename(f)[:-5]
    if base in('index','pools') or base.startswith('drs-'): continue
    d=json.load(open(f))
    if 'levels' not in d: continue
    ch=False
    for lv in d['levels'].values():
        for x in lv:
            q=x['q']
            for i,b in enumerate(x['a']):
                pre=before_blank(q,i); low=[y.lower() for y in b]; n0=len(b)
                # R1 was/were after if/wish/as if for singular subjects
                if low==['were'] and re.search(r"(?:\b(?:I|he|she|it)|\{[mf]\d\}|\bmy (?:brother|sister|mum|dad|friend))\s*$",pre.strip(),re.I) and re.search(r'\b(if|wish|as if|only|suppose|imagine)\b',pre,re.I):
                    add(b,['was'],'was/were')
                # R2 simple past for 'had pp' with before/after/as soon as
                if len(b)==1 and re.search(r'\b(after|before|as soon as)\b',q,re.I) and not re.search(r'by the time|until|had been',q+b[0],re.I):
                    m=re.fullmatch(r"had(?: ("+ADV+r"))? (\w+)",b[0],re.I); mn=re.fullmatch(r"(?:hadn't|had not)(?: (\w+))? (\w+)",b[0],re.I)
                    v=verb_of(q,i)
                    if v and v.lower() not in('be','have') and (m or mn):
                        p=past(v.lower())
                        if p and p!=v.lower() or p==v.lower():
                            if m: new=[(m.group(1)+' ' if m.group(1) else '')+p]
                            else: new=["didn't "+v, "did not "+v]
                            add(b,new,'past-simple-for-before-after')
                # R3 shall with I/we
                if re.search(r'\b(I|we)\s*$',pre.strip(),re.I) and any(y.startswith('will ') or y.startswith("won't ") for y in b):
                    new=[]
                    for y in b:
                        if y.startswith('will '): new.append('shall '+y[5:])
                        elif y.startswith("won't "): new.append("shan't "+y[6:])
                    add(b,new,'shall')
                # R4 should -> ought to
                if base in('modals-advice','modals-all') and low==['should'] and pre.strip() and not q.startswith('___'):
                    add(b,['ought to'],'should/ought to')
                # R5 have to <-> must
                if low in (['have to'],['has to']) and re.search(r'\b(I|we|you|they|he|she|it)\s*$|\{[mf]\d\}\s*$',pre.strip(),re.I) and not re.search(r"\b(don't|doesn't|didn't|do|does|did|will|yesterday|last|ago|tomorrow|next|used)\b",q,re.I) and '?' not in q:
                    add(b,['must'],'have to/must')
                if base=='modals-obligation' and low==['must'] and re.search(r'\b(I|we|you|they)\s*$',pre.strip(),re.I) and not re.search(r'\b(be|deduc)',q,re.I):
                    add(b,['have to'],'must/have to')
                if len(b)!=n0: ch=True
    if ch and not DRY:
        json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
print(dict(cnt))
