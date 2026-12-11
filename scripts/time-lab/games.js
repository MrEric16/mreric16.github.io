/* ---------- games ---------- */
var raf=null;
function stopRaf(){ if(raf){ cancelAnimationFrame(raf); raf=null; } }
function gamePicker(){ return LEVELS.map(function(L){return L[0];}); }
function targetsFor(lv,seed){ var r=RNG('game'+lv+seed); return pickTimes(r,lv,10,{not0:false,special:false}); }
function endScreen(kind,lv,score){
  var key='tt_best_'+kind+'_'+lv, best=lsGet(key); if(best==null||score>best){ lsSet(key,score); }
  var msg=score>=90?'Bang on time! Brilliant.':score>=70?'Very good. You read clocks well.':score>=40?'Good start. Play again to beat it.':'Keep practising. Try the Easy level first.';
  return '<div class="tt-done" style="text-align:center"><span style="font-family:\'Baloo 2\',sans-serif;font-size:34px">'+score+' / 100</span><br>'+msg+(best!=null&&score<=best?'<br><small>Your best: '+best+'</small>':'<br><small>New best!</small>')+'</div>';
}
/* ===== Bang on Time ===== */
var BANG={easy:{speed:3,off:[20,50]},medium:{speed:4.5,off:[25,60]},hard:{speed:6,off:[30,75]}};
function pointsFor(d){ return d===0?10:d<=1?8:d<=2?6:d<=4?3:d<=7?1:0; }
function viewBang(lv){
  if(!BANG[lv]){ location.hash=''; return; }
  var seed=Date.now()%100000, T=targetsFor(lv,seed), turn=0, score=0, now=0, running=false, last=0, tgt=0, rr=RNG('bang'+seed);
  var h='<a class="back-link" href="#">← Telling the time</a><div class="section-head"><h2>Bang on Time</h2></div><div class="tt-lv">'+LEVELS.map(function(L){ return '<a class="'+(L[0]===lv?'on':'')+'" href="#bang/'+L[0]+'">'+L[1]+'</a>'; }).join('')+'</div>';
  h+='<div class="tt-boxes"><div class="tt-box"><b>Score</b><span id="bgScore">0</span></div><div class="tt-box"><b>Turn</b><span id="bgTurn">1 / 10</span></div></div><div class="tt-stage" id="bgStage"></div><div class="tt-words" id="bgWords"></div><div class="tt-res" id="bgRes"></div><button type="button" class="tt-stop" id="bgBtn">STOP THE CLOCK</button><div id="bgEnd"></div>';
  APP.innerHTML=h;
  var stage=document.getElementById('bgStage'), words=document.getElementById('bgWords'), res=document.getElementById('bgRes'), btn=document.getElementById('bgBtn');
  function draw(){ var hd=((now/60)%12)*30, md=(now%60)*6; stage.innerHTML=clock(0,{hourDeg:hd,minDeg:md,label:'running clock'}); }
  function start(){
    tgt=T[turn]; var off=rr.int(BANG[lv].off[0],BANG[lv].off[1]); now=((tgt-off)%1440+1440)%1440; last=0; running=true;
    words.innerHTML='It’s '+say(tgt,{special:lv==='hard'})+'<small>Stop the clock at this time</small>'; res.textContent=''; btn.textContent='STOP THE CLOCK'; btn.className='tt-stop';
    document.getElementById('bgTurn').textContent=(turn+1)+' / 10'; stopRaf(); raf=requestAnimationFrame(tick);
  }
  function tick(ts){ if(!running) return; if(!last) last=ts; var dt=Math.min(ts-last,100); last=ts; now+=BANG[lv].speed*dt/1000; draw();
    var over=(((now-tgt)%1440)+1440)%1440; if(over>12&&over<720){ finish(true); return; } raf=requestAnimationFrame(tick); }
  function finish(late){
    if(!running) return; running=false; stopRaf();
    var diff=(((now-tgt+720)%1440)+1440)%1440-720, d=Math.round(Math.abs(diff)), pts=late?0:pointsFor(d);
    // show the exact minute the player stopped on
    var shown=((Math.round(now)%1440)+1440)%1440; now=shown; draw();
    score+=pts; document.getElementById('bgScore').textContent=score;
    var m=late?'Too late! The clock went past '+say(tgt)+'.':d===0?'BANG ON TIME! +'+pts:'You stopped at '+say(shown)+'. That is '+d+' minute'+(d>1?'s':'')+(diff<0?' early':' late')+'. +'+pts;
    res.textContent=m; turn++;
    if(turn>=10){ btn.textContent='See my score'; btn.className='tt-stop next'; } else { btn.textContent='Next turn'; btn.className='tt-stop next'; }
  }
  var first=true;
  btn.addEventListener('click',function(){
    if(first){ first=false; start(); return; }
    if(running) finish(false);
    else if(turn>=10){ btn.style.display='none'; res.textContent=''; words.textContent=''; document.getElementById('bgEnd').innerHTML=endScreen('bang',lv,score)+'<div class="tt-act"><a class="tt-btn main" href="#bang/'+lv+'" id="bgAgain">Play again</a><a class="tt-btn" href="#">All exercises</a></div>'; document.getElementById('bgAgain').addEventListener('click',function(e){ e.preventDefault(); viewBang(lv); }); }
    else start();
  });
  document.addEventListener('keydown',bangKey); window.__bangKey=bangKey; function bangKey(e){ if(!document.getElementById('bgBtn')){ document.removeEventListener('keydown',bangKey); return; } if(e.code==='Space'&&e.target.tagName!=='A'){ e.preventDefault(); btn.click(); } }
  draw(); words.innerHTML='Ready?<small>Read the time in words. When the hands show it, tap STOP.</small>'; btn.textContent='START'; btn.className='tt-stop next';
}
/* ===== Set the Time ===== */
var SETT={easy:{mt:15,ht:13},medium:{mt:15,ht:12},hard:{mt:9,ht:9}};
function viewSet(lv){
  if(!SETT[lv]){ location.hash=''; return; }
  var seed=Date.now()%100000, T=targetsFor(lv,seed), turn=0, score=0, hd=0, md=0, sel='m', checked=false;
  var h='<a class="back-link" href="#">← Telling the time</a><div class="section-head"><h2>Set the Time</h2></div><div class="tt-lv">'+LEVELS.map(function(L){ return '<a class="'+(L[0]===lv?'on':'')+'" href="#set/'+L[0]+'">'+L[1]+'</a>'; }).join('')+'</div>';
  h+='<div class="tt-boxes"><div class="tt-box"><b>Score</b><span id="stScore">0</span></div><div class="tt-box"><b>Turn</b><span id="stTurn">1 / 10</span></div></div><div class="tt-words" id="stWords"></div><div class="tt-sw"><button type="button" data-h="m" class="on">Minute hand</button><button type="button" data-h="h">Hour hand</button></div><div class="tt-stage" id="stStage"></div><div class="tt-res" id="stRes"></div><button type="button" class="tt-stop next" id="stBtn">CHECK</button><div id="stEnd"></div>';
  APP.innerHTML=h;
  var stage=document.getElementById('stStage'), words=document.getElementById('stWords'), res=document.getElementById('stRes'), btn=document.getElementById('stBtn');
  function draw(ghost){ stage.innerHTML=clock(0,{hourDeg:hd,minDeg:md,handles:!checked,sel:sel,ghost:ghost,label:'clock to set'}); var svg=stage.querySelector('svg'); wire(svg); }
  function setSel(s){ sel=s; Array.prototype.forEach.call(document.querySelectorAll('.tt-sw button'),function(b){ b.classList.toggle('on',b.getAttribute('data-h')===s); }); }
  document.querySelector('.tt-sw').addEventListener('click',function(e){ var b=e.target.closest('button'); if(!b||checked) return; setSel(b.getAttribute('data-h')); draw(); });
  function ang(svg,e){ var r=svg.getBoundingClientRect(), s=r.width/208, cx=r.left+r.width/2, cy=r.top+r.height/2; var dx=e.clientX-cx, dy=e.clientY-cy; return {a:(Math.atan2(dx,-dy)*180/Math.PI+360)%360, d:Math.sqrt(dx*dx+dy*dy)/s}; }
  function wire(svg){
    var dragging=false;
    function tipDist(deg,len,e){ var r=svg.getBoundingClientRect(), s=r.width/208; var x=r.left+r.width/2+Math.sin(deg*Math.PI/180)*len*s, y=r.top+r.height/2-Math.cos(deg*Math.PI/180)*len*s; return Math.hypot(e.clientX-x,e.clientY-y)/s; }
    svg.addEventListener('pointerdown',function(e){ if(checked) return; e.preventDefault(); var dm=tipDist(md,72,e), dh=tipDist(hd,44,e); if(dm<22||dh<22){ if(dm<=dh) setSel('m'); else setSel('h'); }
      dragging=true; try{ svg.setPointerCapture(e.pointerId); }catch(_){} move(e); });
    svg.addEventListener('pointermove',function(e){ if(dragging) move(e); });
    function end(){ dragging=false; }
    svg.addEventListener('pointerup',end); svg.addEventListener('pointercancel',end);
    function move(e){ var p=ang(svg,e); if(p.d<8) return; if(sel==='m') md=p.a; else hd=p.a; var g=svg.querySelector(sel==='m'?'.mh':'.hh'), t=svg.querySelector(sel==='m'?'.tm':'.th'); if(g) g.setAttribute('transform','rotate('+p.a+')'); if(t) t.setAttribute('transform','rotate('+p.a+')'); }
  }
  function begin(){
    checked=false; hd=0; md=0; setSel('m'); var tgt=T[turn]; btn.textContent='CHECK'; btn.className='tt-stop next'; res.textContent='';
    words.innerHTML='It’s '+say(tgt,{special:lv==='hard'})+'<small>'+(tgt===0||tgt===720?'':clue(tgt))+'</small>'; document.getElementById('stTurn').textContent=(turn+1)+' / 10'; draw();
  }
  btn.addEventListener('click',function(){
    var tgt=T[turn];
    if(checked){ turn++; if(turn>=10){ btn.style.display='none'; stage.innerHTML=''; words.textContent=''; res.textContent=''; document.querySelector('.tt-sw').style.display='none'; document.getElementById('stEnd').innerHTML=endScreen('set',lv,score)+'<div class="tt-act"><a class="tt-btn main" href="#set/'+lv+'" id="stAgain">Play again</a><a class="tt-btn" href="#">All exercises</a></div>'; document.getElementById('stAgain').addEventListener('click',function(e){ e.preventDefault(); viewSet(lv); }); } else begin(); return; }
    var eh=(H12(tgt)%12)*30+MM(tgt)*0.5, em=MM(tgt)*6, dM=angDiff(md,em), dH=angDiff(hd,eh), okM=dM<=SETT[lv].mt, okH=dH<=SETT[lv].ht;
    checked=true; var pts=(okM?5:0)+(okH?5:0); score+=pts*1; document.getElementById('stScore').textContent=score;
    res.innerHTML=(okM&&okH)?'Correct! +10':(!okM&&!okH)?'Both hands are in the wrong place. +0':!okM?'The hour hand is right. The minute hand is not. +5':'The minute hand is right. The hour hand is not. +5';
    if(!(okM&&okH)) res.innerHTML+='<br><small style="font-weight:700">The faint hands show the right answer. Remember: the hour hand moves a little as the minutes pass.</small>';
    draw({h:eh,m:em}); btn.textContent=turn>=9?'See my score':'Next turn';
  });
  begin();
}
/* ---------- router ---------- */
function route(){
  stopRaf(); var h=location.hash.replace(/^#/,''), m;
  document.title='Telling the time (lab) | Mr Eric’s Lounge';
  if((m=h.match(/^ex(\d+)\/(\w+)$/))) viewEx(+m[1],m[2]);
  else if((m=h.match(/^ex(\d+)$/))) location.hash='ex'+m[1]+'/easy';
  else if(h==='bang'||h==='set') location.hash=h+'/easy';
  else if((m=h.match(/^bang\/(\w+)$/))) viewBang(m[1]);
  else if((m=h.match(/^set\/(\w+)$/))) viewSet(m[1]);
  else viewHome();
  window.scrollTo(0,0);
}
window.addEventListener('hashchange',route);
window.TT={H12:H12,MM:MM,PER:PER,dig:dig,say:say,clue:clue,parseDig:parseDig,parseWords:parseWords,eqTime:eqTime,approxOK:approxOK,parseDur:parseDur,GEN:GEN,RNG:RNG};
route();
