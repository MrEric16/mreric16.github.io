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
      if(!robot && iv.length >= 6){ var m6 = iv.slice(-6).reduce(function(a, b){ return a + b; }, 0) / 6; if(m6 < 45) robot = true; }
      if(!robot && iv.length >= 8){ var mean = iv.reduce(function(a, b){ return a + b; }, 0) / iv.length, sd = Math.sqrt(iv.reduce(function(a, b){ return a + (b - mean) * (b - mean); }, 0) / iv.length); if(sd < 5 && mean < 250) robot = true; }
      if(robot){ e.stopImmediatePropagation(); wipe('That was typed too fast to be a person. Type it yourself.'); return; }
    }
    g.sh = inp.value; g.key = 0;
  }, true);
  inp._g = g;
}
// Anti-screenshot: each word is drawn as two complementary halves shown alternately (~30 Hz). The eye merges them; a single screenshot or photo catches only one half.
// The text is also hidden whenever the page loses focus or a screenshot shortcut is pressed.
var FF_IO = null, FF_MOTION = false; /* flicker switched off: unreadable live. Set true to re-enable */
try{ if(false) FF_MOTION = !(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }catch(e){}
function ffSplit(full, w, h, wrap){
  wrap.classList.add('ff'); wrap.style.width = w + 'px'; wrap.style.height = h + 'px';
  full.style.width = w + 'px'; full.style.height = h + 'px';
  if(!FF_MOTION){ wrap.appendChild(full); return; }
  try{
    var W = full.width, H = full.height, a = document.createElement('canvas'), b = document.createElement('canvas');
    a.width = b.width = W; a.height = b.height = H;
    a.style.width = b.style.width = w + 'px'; a.style.height = b.style.height = h + 'px';
    var ga = a.getContext('2d'), gb = b.getContext('2d'), s = full.getContext('2d').getImageData(0, 0, W, H).data;
    var da = ga.createImageData(W, H), db = gb.createImageData(W, H), blk = Math.max(2, Math.round(2 * W / w)), bw = Math.ceil(W / blk), bh = Math.ceil(H / blk), asg = new Uint8Array(bw * bh), k, x, y, i, t;
    for(k = 0; k < asg.length; k++) asg[k] = Math.random() < 0.5 ? 1 : 0;
    for(y = 0; y < H; y++) for(x = 0; x < W; x++){
      i = (y * W + x) * 4; if(!s[i + 3]) continue;
      t = asg[((y / blk) | 0) * bw + ((x / blk) | 0)] ? da.data : db.data;
      t[i] = s[i]; t[i + 1] = s[i + 1]; t[i + 2] = s[i + 2]; t[i + 3] = s[i + 3];
    }
    // decoy blocks in the text colour, different in each half: they look like faint grain when merged, but wreck a single frame
    var cr = 0, cg = 0, cb = 0, n = 0;
    for(i = 0; i < s.length; i += 4){ if(s[i + 3] > 200){ cr += s[i]; cg += s[i + 1]; cb += s[i + 2]; n++; } }
    if(n){ cr = (cr / n) | 0; cg = (cg / n) | 0; cb = (cb / n) | 0;
      [da.data, db.data].forEach(function(dd){
        for(var by = 0; by < bh; by++) for(var bx = 0; bx < bw; bx++){
          if(Math.random() > 0.16) continue;
          for(var yy = by * blk; yy < Math.min(H, by * blk + blk); yy++) for(var xx = bx * blk; xx < Math.min(W, bx * blk + blk); xx++){ i = (yy * W + xx) * 4; if(!dd[i + 3]){ dd[i] = cr; dd[i + 1] = cg; dd[i + 2] = cb; dd[i + 3] = 255; } }
        }
      });
    }
    ga.putImageData(da, 0, 0); gb.putImageData(db, 0, 0);
    wrap.appendChild(a); wrap.appendChild(b);
    if(window.IntersectionObserver){
      if(!FF_IO) FF_IO = new IntersectionObserver(function(es){ es.forEach(function(en){ en.target.classList.toggle('on', en.isIntersecting); }); }, { rootMargin: '80px' });
      setTimeout(function(){ FF_IO.observe(wrap); }, 0);
    } else wrap.classList.add('on');
  }catch(e){ wrap.innerHTML = ''; wrap.appendChild(full); }
}
(function(){
  var lock = 0, root = document.documentElement;
  function chk(){ var hide = document.hidden || (document.hasFocus && !document.hasFocus()) || Date.now() < lock; root.classList.toggle('ff-hide', !!hide); }
  window.addEventListener('blur', chk); window.addEventListener('focus', chk); document.addEventListener('visibilitychange', chk);
  document.addEventListener('keydown', function(e){
    var shot = e.key === 'PrintScreen' || e.code === 'PrintScreen' || (e.metaKey && e.shiftKey && /^(Digit[345]|KeyS)$/.test(e.code)) || (e.ctrlKey && e.shiftKey && e.code === 'KeyS');
    if(shot){ lock = Date.now() + 2500; chk(); setTimeout(chk, 2600); }
  }, true);
  document.addEventListener('keyup', function(e){ if(e.key === 'PrintScreen'){ lock = Date.now() + 2500; chk(); setTimeout(chk, 2600); } }, true);
  setInterval(chk, 300); chk();
})();

var TTREG=[], TTSAY=[];
function ttRoundWord(wd){ return wd; }
function ttWords(node){
  var txt=node.nodeValue; if(!txt||!txt.trim()) return;
  var par=node.parentNode, cs0=par.nodeType===1?par:par.parentNode, frag=document.createElement('span'); frag.className='tt-cvs';
  txt.split(/(\s+)/).forEach(function(part){
    if(!part) return;
    if(/^\s+$/.test(part)){ frag.appendChild(document.createTextNode(' ')); return; }
    var wrap=document.createElement('span'); wrap.className='ff tt-cvw'; frag.appendChild(wrap);
    var r={c:wrap,kind:'t',text:part,el:cs0}; TTREG.push(r); ttDrawWord(r);
  });
  par.replaceChild(frag,node);
}
function ttDrawWord(r){
  var cs=getComputedStyle(r.el), font=cs.fontStyle+' '+cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily, dpr=window.devicePixelRatio||1;
  var m=document.createElement('canvas').getContext('2d'); m.font=font; var tm=m.measureText(r.text);
  var asc=Math.ceil(tm.fontBoundingBoxAscent||parseFloat(cs.fontSize)*.95), desc=Math.ceil(tm.fontBoundingBoxDescent||parseFloat(cs.fontSize)*.3), w=Math.ceil(tm.width)+1, h=asc+desc;
  var c=document.createElement('canvas'); c.width=w*dpr; c.height=h*dpr;
  var g=c.getContext('2d'); g.setTransform(dpr,0,0,dpr,0,0); g.font=font; g.fillStyle=cs.color; g.textBaseline='alphabetic'; g.fillText(r.text,0,asc);
  r.c.innerHTML=''; r.c.style.verticalAlign=(-desc)+'px'; ffSplit(c,w,h,r.c);
}
function ttSvgSrc(src){
  var rs=getComputedStyle(document.documentElement);
  return src.replace(/var\((--[a-z-]+)\)/g,function(m,v){ return rs.getPropertyValue(v).trim()||'#333'; }).replace(/font-family="[^"]*"/g,'font-family="Arial,Helvetica,sans-serif"');
}
function ttDrawSvg(r){
  var w=r.w,h=r.h,dpr=window.devicePixelRatio||1;
  var img=new Image(); img.onload=function(){ var c=document.createElement('canvas'); c.width=w*dpr; c.height=h*dpr; var g=c.getContext('2d'); g.setTransform(dpr,0,0,dpr,0,0); g.drawImage(img,0,0,w,h); r.c.innerHTML=''; ffSplit(c,w,h,r.c); };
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
    var b=s.getBoundingClientRect(), w=Math.round(b.width)||128, h=Math.round(b.height)||128, c=document.createElement('span');
    c.className='ff tt-cvw'; c.style.width=w+'px'; c.style.height=h+'px';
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
