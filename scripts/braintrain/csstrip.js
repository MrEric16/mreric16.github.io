// stdin: CSS; stdout: CSS without comments and without theme/dark-mode rules (selectors naming app themes)
const postcss=require('postcss'),fs=require('fs');
const root=postcss.parse(fs.readFileSync('/dev/stdin','utf8'));
root.walkComments(c=>c.remove());
const bad=s=>/theme|dark-mode|xm-|uae/.test(s);
root.walkRules(r=>{ if(r.parent&&r.parent.type==='atrule'&&/keyframes/.test(r.parent.name))return;
  const keep=r.selectors.filter(s=>!bad(s)); if(!keep.length)r.remove(); else r.selector=keep.join(','); });
root.walkAtRules(a=>{ if(a.nodes&&!a.nodes.length)a.remove(); });
process.stdout.write(root.toString());
