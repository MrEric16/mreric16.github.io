// Keeps only CSS rules whose class/id tokens all occur in the given text (the page's own HTML+JS); drops theme rules.
// usage: NODE_PATH=... node cssfilter.js <css-in> <tokens-text-file> <css-out>
const postcss=require('postcss'),fs=require('fs');
const [,, cssIn, tokFile, out]=process.argv;
const TOK=new Set((fs.readFileSync(tokFile,'utf8').match(/[A-Za-z_][\w-]*/g)||[]));
const root=postcss.parse(fs.readFileSync(cssIn,'utf8'));
const ok=sel=>{const t=[...sel.matchAll(/[.#]([A-Za-z_][\w-]*)/g)].map(x=>x[1]);
  return t.length>0&&t.every(x=>TOK.has(x))&&!/theme|dark-mode|xm-|uae/.test(sel)};
const anims=new Set();
function prune(node){
  node.each(n=>{
    if(n.type==='rule'){
      if(n.parent.type==='atrule'&&/keyframes/.test(n.parent.name))return;
      const keep=n.selectors.filter(ok);
      if(!keep.length){n.remove();return}
      n.selector=keep.join(',');
      n.walkDecls(/^animation(-name)?$/,d=>d.value.split(/[\s,]+/).forEach(w=>anims.add(w)));
    }else if(n.type==='atrule'){
      if(/font-face|import|charset/.test(n.name)){n.remove();return} if(/keyframes/.test(n.name))return;
      if(n.nodes){prune(n);if(!n.nodes.length)n.remove()}
    }
  });
}
root.walkComments(c=>c.remove());
prune(root);
root.walkAtRules(/keyframes/,a=>{if(!anims.has(a.params))a.remove()});
fs.writeFileSync(out,root.toString());
console.error('kept bytes',root.toString().length);
