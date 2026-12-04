// Splits the main app's delegated document click listener (the one holding every data-action branch) into
// {action: "const x = e.target.closest(...); if(x){...}"} so a standalone page can keep only the branches its games use.
// usage: node handlers.js <index.html> <out.json>
const acorn=require('acorn'),fs=require('fs');
const html=fs.readFileSync(process.argv[2],'utf8');
const re=/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g;let m,sc=[];while((m=re.exec(html)))sc.push(m[1]);
const code=sc.reduce((a,b)=>b.length>a.length?b:a,'');
const st=acorn.parse(code,{ecmaVersion:'latest',allowReturnOutsideFunction:true}).body;
const out={};
for(const s of st){
  if(s.type!=='ExpressionStatement'||s.expression.type!=='CallExpression')continue;
  const c=s.expression.callee;
  if(c.type!=='MemberExpression'||c.property.name!=='addEventListener')continue;
  const txt=code.slice(s.start,s.end);
  if(!/site-presence-footer/.test(txt)||!/data-action/.test(txt))continue;
  const fn=s.expression.arguments[1];const body=fn.body.body;
  const decls={};
  for(const b of body){
    if(b.type==='VariableDeclaration'){
      const d=b.declarations[0];const t=code.slice(b.start,b.end);
      const acts=[...t.matchAll(/data-action="([\w-]+)"/g)].map(x=>x[1]);
      if(d.id.type==='Identifier'&&acts.length)decls[d.id.name]={t,acts};
    }else if(b.type==='IfStatement'&&b.test.type==='Identifier'&&decls[b.test.name]){
      const d=decls[b.test.name];const t=d.t+'\n'+code.slice(b.start,b.end);
      d.acts.forEach(a=>out[a]=t);
    }
  }
}
fs.writeFileSync(process.argv[3],JSON.stringify(out));
console.error('actions',Object.keys(out).length);
