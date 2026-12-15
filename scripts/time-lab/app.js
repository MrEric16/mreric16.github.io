/* ---------- app ---------- */
var APP=document.getElementById('app');
function esc(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
var LEVELS=[['easy','Easy'],['medium','Medium'],['hard','Hard']];
var LVSUB={easy:"o'clock, half, quarter",medium:'every 5 minutes',hard:'any minute'};
function lsGet(k){ try{ var v=localStorage.getItem(k); return v?JSON.parse(v):null; }catch(e){ return null; } }
function lsSet(k,v){ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} }
function skey(ex,lv){ return 'tt2_'+ex+'_'+lv; }
function doneCount(ex,lv){ var s=lsGet(skey(ex,lv)); if(!s||!s.d) return 1; return 1+Object.keys(s.d).filter(function(k){return +k>0;}).length; }
var SEEDV='v2';
var CACHE={};
function items(ex,lv){ var k=ex+lv; return CACHE[k]||(CACHE[k]=GEN[ex](RNG('tt'+ex+lv+SEEDV),lv)); }
function gameIcon(kind){
  return kind==='bang'
   ? '<svg viewBox="-104 -104 208 208" aria-hidden="true"><circle r="96" fill="var(--cream)" stroke="var(--ink)" stroke-width="8"/><line y2="-52" stroke="var(--ink)" stroke-width="12" stroke-linecap="round" transform="rotate(150)"/><line y2="-78" stroke="#B3261E" stroke-width="7" stroke-linecap="round" transform="rotate(40)"/><circle r="9" fill="var(--ink)"/></svg>'
   : '<svg viewBox="-104 -104 208 208" aria-hidden="true"><circle r="96" fill="var(--cream)" stroke="var(--ink)" stroke-width="8"/><line y2="-50" stroke="var(--ink)" stroke-width="12" stroke-linecap="round" transform="rotate(-30)"/><line y2="-78" stroke="var(--ink)" stroke-width="7" stroke-linecap="round" transform="rotate(120)"/><circle cx="0" cy="-78" r="12" fill="var(--gold)" stroke="var(--ink)" stroke-width="4" transform="rotate(120)"/><circle r="9" fill="var(--ink)"/></svg>';
}
function viewHome(){
  var h='<a class="back-link" href="grammar.html">\u2190 Back to Grammar Practice</a><div class="section-head"><h2>Telling the time</h2></div>';
  h+='<p class="tt-sub">13 exercises, 20 items each. The first item in every set is solved for you. </p><div class="tt-grid">';
  for(var ex=1;ex<=13;ex++){
    h+='<div class="tt-card"><h3><i>'+ex+'</i>'+esc(EX[ex].t)+'</h3><p>'+esc(EX[ex].d)+'</p><div class="tt-pills">';
    LEVELS.forEach(function(L){ var c=doneCount(ex,L[0]); h+='<a class="tt-pill'+(c>=N_PER?' full':'')+'" href="#ex'+ex+'/'+L[0]+'">'+L[1]+'<small>'+c+' / '+N_PER+'</small></a>'; });
    h+='</div></div>';
  }
  h+='</div><div class="tt-h">Games</div><div class="tt-grid">';
  [['bang','Bang on Time','Read the time in words. Stop the clock exactly when the hands show it. 10 turns.'],['set','Set the Time','Read the time in words. Put the hour hand and the minute hand in the right places. 10 turns.']].forEach(function(g){
    h+='<div class="tt-card"><div class="tt-game">'+gameIcon(g[0])+'<div><h3>'+g[1]+'</h3><p>'+g[2]+'</p></div></div><div class="tt-pills">';
    LEVELS.forEach(function(L){ var b=lsGet('tt_best_'+g[0]+'_'+L[0]); h+='<a class="tt-pill" href="#'+g[0]+'/'+L[0]+'">'+L[1]+'<small>'+(b!=null?'best '+b+' / 100':LVSUB[L[0]])+'</small></a>'; });
    h+='</div></div>';
  });
  APP.innerHTML=h+'</div>';
}
function esc2(x){ return x; }
function ttSid(s){ var k=TTSAY.indexOf(s); return k<0?TTSAY.push(s)-1:k; }
function itemHtml(it,i,st){
  var n=i+1, d=st.d[i], cls='tt-item'+(i===0?' ws':d===1?' ok':d===3?' ok':'');
  var h='<div class="'+cls+'" data-i="'+i+'"><span class="tt-num">'+n+'</span><div class="tt-main">';
  if(i===0) h+='<div class="tt-example"><b>Worked example.</b> '+it.worked+'</div>';
  if(it.prompt) h+=it.prompt;
  if(it.listen) h+='<div class="tt-prompt"><button type="button" class="tt-play" data-say="'+ttSid(it.listen)+'" data-rate="0.85">&#9654; Listen</button><button type="button" class="tt-play slow" data-say="'+ttSid(it.listen)+'" data-rate="0.6">Slowly</button></div><div class="tt-fb tt-nov" style="display:none"></div>';
  if(it.kind==='type'){
    var val=i===0?it.show:(d===1?(st.v&&st.v[i]||it.show):'');
    var locked=(i===0||d===1);
    h+='<div class="tt-row"><input type="text" class="gg-inp tt-inp" inputmode="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="'+esc(it.ph||'')+'" value="'+esc(val)+'"'+(locked?' readonly':'')+' aria-label="Your answer"><button type="button" class="gg-ichk tt-chk"'+(locked?' style="display:none"':'')+'>Check</button></div><div class="tt-fb"></div>';
  } else {
    var wr=(st.w&&st.w[i])||[];
    h+='<div class="tt-opts'+(it.grid?'':' row')+'">'+it.opts.map(function(o,k){ var c='tt-opt', dis=(i===0||d!==undefined);
      if(i===0&&k===it.correct) c+=' right'; else if(d!==undefined&&k===it.correct) c+=' right'; else if(wr.indexOf(k)>-1){ c+=' wrong'; dis=true; }
      return '<button type="button" class="'+c+'" data-k="'+k+'"'+(dis?' disabled':'')+'>'+o+'</button>'; }).join('')+'</div><div class="tt-fb"></div>';
  }
  return h+'</div></div>';
}
function viewEx(ex,lv){
  if(!EX[ex]||!minutesLevel(lv)){ location.hash=''; return; }
  var list=items(ex,lv), st=lsGet(skey(ex,lv))||{d:{},v:{},w:{}}; st.d=st.d||{}; st.v=st.v||{}; st.w=st.w||{};
  function save(){ lsSet(skey(ex,lv),st); }
  var h='<a class="back-link" href="#">← All exercises</a><div class="section-head"><h2>'+ex+'. '+esc(EX[ex].t)+'</h2></div>';
  h+='<div class="tt-lv">'+LEVELS.map(function(L){ return '<a class="'+(L[0]===lv?'on':'')+'" href="#ex'+ex+'/'+L[0]+'">'+L[1]+'</a>'; }).join('')+'</div>';
  h+='<div class="tt-bar"><span>'+LVSUB[lv]+'</span><span id="ttScore"></span></div><div class="gg-list" id="ttList">'+list.map(function(it,i){ return itemHtml(it,i,st); }).join('')+'</div><div id="ttEnd"></div>';
  h+='<div class="tt-act"><a class="tt-btn" href="#ex'+ex+'/'+lv+'" id="ttReset">Start this level again</a>'+(ex<13?'<a class="tt-btn main" href="#ex'+(ex+1)+'/'+lv+'">Next exercise →</a>':'<a class="tt-btn main" href="#">All exercises</a>')+'</div>';
  APP.innerHTML=h;
  var root=document.getElementById('ttList');
  function arm(scope){ ttPaint(scope); scope.querySelectorAll('input').forEach(function(inp){ if(!inp.readOnly) ttGuard(inp,function(){ inp.classList.remove('gg-bad'); }); }); }
  arm(root);
  function score(){ var ok=0,dn=1; for(var k in st.d){ dn++; if(st.d[k]===1) ok++; } ok+=1;
    document.getElementById('ttScore').textContent=ok+' correct · '+dn+' / '+N_PER+' done';
    document.getElementById('ttEnd').innerHTML=dn>=N_PER?'<div class="tt-done">Level finished: '+ok+' / '+N_PER+' correct.'+(ok===N_PER?' Perfect!':'')+'</div>':''; }
  function rerender(i){ var el=root.querySelector('[data-i="'+i+'"]'); var tmp=document.createElement('div'); tmp.innerHTML=itemHtml(list[i],i,st); var nel=tmp.firstChild; el.replaceWith(nel); arm(nel); score(); }
  var fails={};
  function checkType(i){
    var el=root.querySelector('[data-i="'+i+'"]'), inp=el.querySelector('input'), fb=el.querySelector('.tt-fb:not(.tt-nov)'), it=list[i];
    var v=(inp._g?inp._g.sh:inp.value).trim(); if(!v){ inp.focus(); return; }
    var res=it.check(v);
    if(res.ok&&!res.same){ st.d[i]=1; st.v[i]=v; save(); rerender(i); var nx=root.querySelector('[data-i="'+(i+1)+'"] input:not([readonly])'); if(nx) nx.focus(); return; }
    if(res.ok&&res.same){ fb.textContent=res.msg; return; }
    fails[i]=(fails[i]||0)+1; el.classList.add('bad'); inp.classList.add('gg-bad');
    fb.textContent=res.msg||'Not quite.';
  }
  root.addEventListener('click',function(e){
    if(!e.isTrusted) return;
    var t=e.target.closest('button'); if(!t) return; var el=t.closest('.tt-item'); if(!el) return; var i=+el.getAttribute('data-i');
    if(t.classList.contains('tt-chk')) checkType(i);
    else if(t.classList.contains('tt-opt')){ var k=+t.getAttribute('data-k'); if(k===list[i].correct){ st.d[i]=((st.w[i]||[]).length?3:1); } else { (st.w[i]=st.w[i]||[]).push(k); } save(); rerender(i); }
    else if(t.classList.contains('tt-play')) speak(TTSAY[+t.getAttribute('data-say')],+t.getAttribute('data-rate'),el);
  });
  root.addEventListener('keydown',function(e){ if(e.key==='Enter'&&e.isTrusted&&e.target.tagName==='INPUT'&&!e.target.readOnly){ e.preventDefault(); checkType(+e.target.closest('.tt-item').getAttribute('data-i')); } });
  root.addEventListener('input',function(e){ if(e.target.tagName==='INPUT'){ e.target.classList.remove('gg-bad'); } });
  document.getElementById('ttReset').addEventListener('click',function(e){ e.preventDefault(); try{ localStorage.removeItem(skey(ex,lv)); }catch(_){} viewEx(ex,lv); window.scrollTo(0,0); });
  score();
}
function minutesLevel(lv){ return lv==='easy'||lv==='medium'||lv==='hard'; }
function speak(text,rate,el){
  var nov=el.querySelector('.tt-nov');
  if(!window.speechSynthesis||!window.SpeechSynthesisUtterance){ nov.style.display='block'; nov.textContent='This device cannot speak. The teacher says: “'+text+'”'; return; }
  try{ speechSynthesis.cancel(); var u=new SpeechSynthesisUtterance(text); u.lang='en-GB'; u.rate=rate||.85;
    var vs=speechSynthesis.getVoices().filter(function(v){ return /^en[-_]GB/i.test(v.lang); }); if(vs[0]) u.voice=vs[0];
    speechSynthesis.speak(u); }catch(e){ nov.style.display='block'; nov.textContent='Could not speak. The teacher says: “'+text+'”'; }
}
