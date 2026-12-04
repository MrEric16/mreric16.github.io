// stdin -> stdout, JS with every comment removed (positions come from the parser, so strings/regex/templates are safe)
const acorn=require('acorn');const t=require('fs').readFileSync('/dev/stdin','utf8');const cm=[];
acorn.parse(t,{ecmaVersion:'latest',allowReturnOutsideFunction:true,onComment:(b,x,s,e)=>cm.push([s,e])});
let o='',p=0;for(const [s,e] of cm){o+=t.slice(p,s);p=e}process.stdout.write(o+t.slice(p));
