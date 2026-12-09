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
                # R6 used to -> would (habitual action verbs only, not states)
                STAT=r'(?:be|have|has|had|like|love|hate|know|live|want|own|believe|belong|need|prefer|seem|look|understand|mean|remember|think|feel|smell|taste|sound|cost|owe|fit|exist|hear|see)'
                post=re.sub(r'^\s*','',q[[m.end() for m in re.finditer(r'___',q)][i]:]) if i<len(list(re.finditer(r'___',q))) else ''
                nxt=post.split(' ')[0].strip('.,?!').lower() if post else ''
                if len(b)==1 and re.fullmatch(r'used to',b[0],re.I) and nxt and not re.fullmatch(STAT,nxt) and not re.match(r'\(',post) and re.search(r'when|as a (child|kid)|every|often|always|used',q,re.I) and not re.search(r"didn't|did not|\?|Did ",q):
                    add(b,['would'],'used to/would')
                if len(b)==1 and re.fullmatch(r'used to ([a-z]+)',b[0],re.I) and not re.fullmatch(r'used to '+STAT,b[0],re.I) and re.search(r'when|as a (child|kid)|every|often|always',q,re.I) and not re.search(r"didn't|did not|\?",q):
                    add(b,['would '+b[0][8:]],'used to/would')
                # R7 can/could -> be able to
                if len(b)==1 and b[0].lower() in('can','could') and base in('modals-ability','modals-all') and '?' not in q and not re.search(r"since|for \d|already|yet|ever|just|n't|not|\bnever",q,re.I):
                    sub=pre.strip().split(' ')[-1] if pre.strip() else ''
                    if sub.lower()=='i': ab={'can':'am able to','could':'was able to'}
                    elif sub.lower() in('he','she','it') or re.fullmatch(r'\{[mf]\d\}',sub): ab={'can':'is able to','could':'was able to'}
                    elif sub.lower() in('you','we','they'): ab={'can':'are able to','could':'were able to'}
                    else: ab=None
                    if ab and (b[0].lower()=='can') == bool(re.search(r'\b(now|today|at the moment|every|usually|can)\b',q+' can')) or (ab and b[0].lower()=='could' and re.search(r'ago|when I was|when he was|when she was|last|yesterday|as a child|little',q,re.I)):
                        add(b,[ab[b[0].lower()]],'can/be able to')
                if len(b)!=n0: ch=True
    if ch and not DRY:
        json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':'))
print(dict(cnt))
