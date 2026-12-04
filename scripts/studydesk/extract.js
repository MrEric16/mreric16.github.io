// Extracts, from the main app's big script, ONLY the code the Study games/timer need (transitive closure of named roots).
// usage: NODE_PATH=<dir with acorn,acorn-walk> node extract.js <index.html> <out.js> root1 root2 ...
const acorn=require('acorn'),walk=require('acorn-walk'),fs=require('fs');
const [,, src, out, ...roots]=process.argv;
const html=fs.readFileSync(src,'utf8');
const re=/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g;let m,sc=[];while((m=re.exec(html)))sc.push(m[1]);
const code=sc.reduce((a,b)=>b.length>a.length?b:a,'');
const stmts=acorn.parse(code,{ecmaVersion:'latest',allowReturnOutsideFunction:true}).body;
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
const refs={};const ids=i=>refs[i]||(refs[i]=(()=>{const s=new Set();walk.full(stmts[i],n=>{if(n.type==='Identifier')s.add(n.name)});return s})());
const need=new Set(),stack=[...roots];
while(stack.length){const n=stack.pop();if(need.has(n)||!decl.has(n))continue;need.add(n);
  for(const i of decl.get(n))for(const r of ids(i)){if(decl.has(r)&&!need.has(r))stack.push(r)}}
const idx=new Set();need.forEach(n=>decl.get(n).forEach(i=>idx.add(i)));
const text=[...idx].sort((a,b)=>a-b).map(i=>code.slice(stmts[i].start,stmts[i].end)).join('\n');
fs.writeFileSync(out,text);
console.error('statements',idx.size,'bytes',text.length);
