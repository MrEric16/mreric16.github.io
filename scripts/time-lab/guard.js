/* ---------- anti-cheat: canvas text, typing guards (generated from grammar.html's guard block by build-time-lab.py) ---------- */
var TT_TOUCH = ('ontouchstart' in window) || (navigator.maxTouchPoints > 0);
function ttNote(msg){
  var d = document.getElementById('ttNote');
  if(!d){ d = document.createElement('div'); d.id = 'ttNote'; d.className = 'gg-note'; document.body.appendChild(d); }
  d.textContent = msg; d.style.display = '';
  clearTimeout(d._t); d._t = setTimeout(function(){ d.style.display = 'none'; }, 3200);
}
function ttGuard(inp, accept){
  var g = { sh: inp.value, ts: [], key: 0 };
  function refuse(msg){ inp.value = g.sh; ttNote(msg); }
  function wipe(msg){ inp.value = ''; g.sh = ''; g.ts = []; g.lock = performance.now() + 1500; ttNote(msg); accept(true); }
  inp.addEventListener('keydown', function(e){ if(e.isTrusted) g.key = e.timeStamp; });
  inp.addEventListener('beforeinput', function(e){
    var t = e.inputType || '', d = e.data == null ? '' : String(e.data);
    if(!e.isTrusted){ e.preventDefault(); return; }
    if(g.lock && performance.now() < g.lock && /^insert/.test(t)){ e.preventDefault(); return; }
    if(/^insertFrom(Paste|Drop|Yank)/.test(t) || t === 'insertFromPasteAsQuotation'){ e.preventDefault(); ttNote('Paste is switched off. Type the answer yourself.'); return; }
    if(d.length > 14 && (t === 'insertText' || t === 'insertReplacementText' || t === 'insertCompositionText')){ e.preventDefault(); ttNote('Type the answer yourself, please.'); return; }
    if(t === 'insertText' && d.length >= 3 && !TT_TOUCH && (e.timeStamp - g.key) > 400){ e.preventDefault(); ttNote('Type the answer yourself, please.'); }
  });
  inp.addEventListener('paste', function(e){ e.preventDefault(); ttNote('Paste is switched off. Type the answer yourself.'); });
  inp.addEventListener('drop', function(e){ e.preventDefault(); });
  inp.addEventListener('input', function(e){
    if(!e.isTrusted){ refuse('Type the answer yourself, please.'); e.stopImmediatePropagation(); return; }
    var now = e.timeStamp, grew = inp.value.length > g.sh.length;
    if(grew){
      g.ts.push(now); if(g.ts.length > 10) g.ts.shift();
      var iv = []; for(var i = 1; i < g.ts.length; i++) iv.push(g.ts[i] - g.ts[i - 1]);
      var fast = 0; for(var j = iv.length - 1; j >= 0 && iv[j] < 22; j--) fast++;
      var robot = fast >= 3;
      if(!robot && iv.length >= 8){ var mean = iv.reduce(function(a, b){ return a + b; }, 0) / iv.length, sd = Math.sqrt(iv.reduce(function(a, b){ return a + (b - mean) * (b - mean); }, 0) / iv.length); if(sd < 5 && mean < 250) robot = true; }
      if(robot){ e.stopImmediatePropagation(); wipe('That was typed too fast to be a person. Type it yourself.'); return; }
    }
    g.sh = inp.value; g.key = 0;
  }, true);
  inp._g = g;
}

var TTREG=[], TTSAY=[];
function ttRoundWord(wd){ return wd; }
function ttWords(node){
  var txt=node.nodeValue; if(!txt||!txt.trim()) return;
  var par=node.parentNode, cs0=par.nodeType===1?par:par.parentNode, frag=document.createElement('span'); frag.className='tt-cvs';
  txt.split(/(\s+)/).forEach(function(part){
    if(!part) return;
    if(/^\s+$/.test(part)){ frag.appendChild(document.createTextNode(' ')); return; }
    var c=document.createElement('canvas'); c.setAttribute('role','presentation'); c.className='tt-cvw';
    frag.appendChild(c); TTREG.push({c:c,kind:'t',text:part,el:cs0}); ttDrawWord(TTREG[TTREG.length-1]);
  });
  par.replaceChild(frag,node);
}
function ttDrawWord(r){
  var cs=getComputedStyle(r.el), font=cs.fontStyle+' '+cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily, dpr=window.devicePixelRatio||1;
  var m=document.createElement('canvas').getContext('2d'); m.font=font; var tm=m.measureText(r.text);
  var asc=Math.ceil(tm.fontBoundingBoxAscent||parseFloat(cs.fontSize)*.95), desc=Math.ceil(tm.fontBoundingBoxDescent||parseFloat(cs.fontSize)*.3), w=Math.ceil(tm.width)+1, h=asc+desc, c=r.c;
  c.width=w*dpr; c.height=h*dpr; c.style.width=w+'px'; c.style.height=h+'px'; c.style.verticalAlign=(-desc)+'px';
  var g=c.getContext('2d'); g.setTransform(dpr,0,0,dpr,0,0); g.clearRect(0,0,w,h); g.font=font; g.fillStyle=cs.color; g.textBaseline='alphabetic'; g.fillText(r.text,0,asc);
}
function ttSvgSrc(src){
  var rs=getComputedStyle(document.documentElement);
  return src.replace(/var\((--[a-z-]+)\)/g,function(m,v){ return rs.getPropertyValue(v).trim()||'#333'; }).replace(/font-family="[^"]*"/g,'font-family="Arial,Helvetica,sans-serif"');
}
function ttDrawSvg(r){
  var w=r.w,h=r.h,dpr=window.devicePixelRatio||1,c=r.c; c.width=w*dpr; c.height=h*dpr; c.style.width=w+'px'; c.style.height=h+'px';
  var img=new Image(); img.onload=function(){ var g=c.getContext('2d'); g.setTransform(dpr,0,0,dpr,0,0); g.clearRect(0,0,w,h); g.drawImage(img,0,0,w,h); };
  img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(ttSvgSrc(r.src));
}
function ttPaint(scope){
  var walker=document.createTreeWalker(scope,NodeFilter.SHOW_TEXT,{acceptNode:function(n){
    var p=n.parentNode; if(!n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
    if(p.closest&&p.closest('.tt-fb,.tt-play,.tt-chk,input,svg,script,style,.tt-cvw')) return NodeFilter.FILTER_REJECT;
    return NodeFilter.FILTER_ACCEPT; }}), nodes=[], n;
  while((n=walker.nextNode())) nodes.push(n);
  nodes.forEach(ttWords);
  scope.querySelectorAll('svg.tt-clock').forEach(function(s){
    var b=s.getBoundingClientRect(), w=Math.round(b.width)||128, h=Math.round(b.height)||128, c=document.createElement('canvas');
    c.className='tt-cvw'; c.setAttribute('role','presentation');
    var src=new XMLSerializer().serializeToString(s).replace('<svg ','<svg width="'+w+'" height="'+h+'" ');
    var r={c:c,kind:'s',src:src,w:w,h:h}; TTREG.push(r); s.parentNode.replaceChild(c,s); ttDrawSvg(r);
  });
}
function ttRepaintAll(){
  TTREG=TTREG.filter(function(r){ return r.c.isConnected; });
  TTREG.forEach(function(r){ try{ if(r.kind==='t') ttDrawWord(r); else ttDrawSvg(r); }catch(e){} });
}
(function(){ var t=0; function again(){ clearTimeout(t); t=setTimeout(ttRepaintAll,60); }
  try{ var mo=new MutationObserver(again); mo.observe(document.documentElement,{attributes:true,attributeFilter:['class','data-theme','style']}); if(document.body) mo.observe(document.body,{attributes:true,attributeFilter:['class','data-theme','style']}); if(document.fonts&&document.fonts.ready) document.fonts.ready.then(again); }catch(e){} })();
