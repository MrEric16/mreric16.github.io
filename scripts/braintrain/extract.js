// Extracts, from the main app's big script, ONLY the code the Study games/timer need (transitive closure of named roots).
// usage: NODE_PATH=<dir with acorn,acorn-walk> node extract.js <index.html> <out.js> root1 root2 ...
const acorn=require('acorn'),walk=require('acorn-walk'),fs=require('fs');
const [,, src, out, ...roots]=process.argv;
const html=fs.readFileSync(src,'utf8');
const re=/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g;let m,sc=[];while((m=re.exec(html)))sc.push(m[1]);
const code=sc.reduce((a,b)=>b.length>a.length?b:a,'');
const stmts=acorn.parse(code,{ecmaVersion:'latest',allowReturnOutsideFunction:true}).body;
// OVERRIDES=<json file>: {name: replacement source} swaps a declaration's text (used to trim MT_EMBEDDED_GAMES to the games we keep)
const OVR=process.env.OVERRIDES?JSON.parse(fs.readFileSync(process.env.OVERRIDES,'utf8')):{};
const text_of=new Map();      // statement index -> replacement text

const GLOB=['window','document','Object','Array','Math','localStorage'];
const EXCL=new Set(['renderRoute']);          // replaced by the page's own router
const decl=new Map();const add=(n,i)=>{if(EXCL.has(n))return;(decl.get(n)||decl.set(n,[]).get(n)).push(i)};
stmts.forEach((st,i)=>{
  if(st.type==='FunctionDeclaration'||st.type==='ClassDeclaration')add(st.id.name,i);
  else if(st.type==='VariableDeclaration')st.declarations.forEach(d=>{if(d.id.type==='Identifier')add(d.id.name,i)});
  else if(st.type==='ExpressionStatement'&&st.expression.type==='AssignmentExpression'){
    let l=st.expression.left,base=l;while(base.type==='MemberExpression')base=base.object;
    if(base.type!=='Identifier'||GLOB.includes(base.name))return;
    // TOOL_MOUNT['x'] = ... is only its own statement; everything else keys by the assigned name
    if(base.name==='TOOL_MOUNT'){ if(l.type==='MemberExpression'&&l.property.value)add('TOOL_MOUNT:'+l.property.value,i); }
    else add(base.name,i);
  }
});
for(const [n,t] of Object.entries(OVR)){(decl.get(n)||[]).forEach(i=>text_of.set(i,t))}
const refs={};const ids=i=>refs[i]||(refs[i]=(()=>{const s=new Set();const node=text_of.has(i)?acorn.parse(text_of.get(i),{ecmaVersion:'latest'}):stmts[i];walk.full(node,n=>{if(n.type==='Identifier')s.add(n.name)});return s})());
const need=new Set(),stack=[],extra=new Set();
for(const r of roots){
  if(r.startsWith('@:')){   // top-level listener whose source contains this substring
    stmts.forEach((st,i)=>{if(st.type==='ExpressionStatement'&&/addEventListener/.test(code.slice(st.start,st.end))&&code.slice(st.start,st.end).includes(r.slice(2)))extra.add(i)});
  } else stack.push(r);
}
extra.forEach(i=>ids(i).forEach(r=>stack.push(r)));
while(stack.length){const n=stack.pop();if(need.has(n)||!decl.has(n))continue;need.add(n);
  for(const i of decl.get(n))for(const r of ids(i)){if(decl.has(r)&&!need.has(r))stack.push(r)}}
const idx=new Set(extra);need.forEach(n=>decl.get(n).forEach(i=>idx.add(i)));
const text=[...idx].sort((a,b)=>a-b).map(i=>text_of.has(i)?text_of.get(i):code.slice(stmts[i].start,stmts[i].end)).join('\n');
// drop every JS comment (they carry internal notes); ranges come from the parser so strings/regex/templates are safe
const cm=[];acorn.parse(text,{ecmaVersion:'latest',allowReturnOutsideFunction:true,onComment:(b,t,st,en)=>cm.push([st,en])});
let clean='',pos=0;for(const [st,en] of cm){clean+=text.slice(pos,st);pos=en}clean+=text.slice(pos);
fs.writeFileSync(out,clean);
console.error('statements',idx.size,'bytes',clean.length);
