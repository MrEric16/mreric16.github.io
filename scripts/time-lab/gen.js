/* ---------- seeded random ---------- */
function RNG(str){
  var h=1779033703^str.length; for(var i=0;i<str.length;i++){ h=Math.imul(h^str.charCodeAt(i),3432918353); h=h<<13|h>>>19; }
  var a=h>>>0;
  var r={ next:function(){ a|=0; a=a+0x6D2B79F5|0; var t=Math.imul(a^a>>>15,1|a); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; } };
  r.int=function(lo,hi){ return lo+Math.floor(r.next()*(hi-lo+1)); };
  r.pick=function(arr){ return arr[Math.floor(r.next()*arr.length)]; };
  r.shuffle=function(arr){ arr=arr.slice(); for(var i=arr.length-1;i>0;i--){ var j=Math.floor(r.next()*(i+1)); var x=arr[i]; arr[i]=arr[j]; arr[j]=x; } return arr; };
  return r;
}
var N_PER=20;
function minutesPool(level){ return level==='easy'?[0,15,30,45]:level==='medium'?[0,5,10,15,20,25,30,35,40,45,50,55]:null; }
// n distinct clock times, kept to sensible hours (hard also has a few night hours, noon and midnight)
function pickTimes(r,level,n,o){
  o=o||{}; var out=[],seen={},tries=0,pool=minutesPool(level);
  while(out.length<n && tries++<9000){
    var tm;
    if(level==='hard'){
      var hr=r.next()<.15?r.int(0,4):r.int(5,23), m=r.next()<.2?r.pick([0,15,30,45]):r.int(0,59); tm=hr*60+m;
    } else tm=r.int(5,23)*60+r.pick(pool);
    if(o.not0&&MM(tm)===0) continue;
    if(o.onlyPast30&&MM(tm)>=30) continue;
    if(level!=='hard'&&tm===720) continue;
    if(level==='hard'&&!o.special&&(tm===0||tm===720)) continue;
    if(seen[tm]) continue; seen[tm]=1; out.push(tm);
  }
  if(level==='hard'&&o.special&&!o.not0){ [[7,720],[14,0]].forEach(function(p){ if(!seen[p[1]]){ delete seen[out[p[0]]]; out[p[0]]=p[1]; seen[p[1]]=1; } }); }
  return out;
}
function sayL(tm,level){ return say(tm,{special:level==='hard'}); }

/* ---------- checkers ---------- */
function chkDig(tm){
  return function(raw){
    var p=parseDig(raw);
    if(!p){ if(parseWords(raw)) return {ok:false,msg:'Use digits here, like 7:10 pm.'}; return {ok:false,msg:'Write the time with digits, like 7:10 pm.'}; }
    if(p.bad) return {ok:false,msg:'Use the 12-hour clock with am or pm (not 24-hour).'};
    if(!p.period) return {ok:false,msg:'Add am or pm.'};
    if(p.h12===H12(tm)&&p.m===MM(tm)) return p.period===PER(tm)?{ok:true}:{ok:false,msg:'The time is right. Check am or pm.'};
    return {ok:false,msg:'Not quite. Look at the hands again.'};
  };
}
function chkWords(tm,approx){
  return function(raw){
    if(parseDig(raw)&&!parseWords(raw)) return {ok:false,msg:'Write it in words, like: ten past seven.'};
    var p=parseWords(raw);
    if(p){
      if(eqTime(p,tm)) return {ok:true};
      if(p.h12===H12(tm)&&p.m===MM(tm)) return {ok:false,msg:'The time is right. Check morning, afternoon, evening or night.'};
      return {ok:false,msg:'Not quite. Look at the hands again.'};
    }
    if(approx&&approxOK(raw,tm)) return {ok:true};
    return {ok:false,msg:'I cannot read that. Write it like: ten past seven.'};
  };
}
function chkDur(mins){
  return function(raw){ var v=parseDur(raw); if(v===null) return {ok:false,msg:'Write it like this: 1 hour 45 minutes.'}; return v===mins?{ok:true}:{ok:false,msg:'Not quite. Count the hours first, then the minutes.'}; };
}
function durText(mins){ var h=Math.floor(mins/60), m=mins%60; var a=[]; if(h) a.push(h+' hour'+(h>1?'s':'')); if(m) a.push(m+' minute'+(m>1?'s':'')); return a.join(' ')||'0 minutes'; }

/* ---------- worked-example text ---------- */
function handsText(tm){
  var h=H12(tm), m=MM(tm), n;
  var s='The short hand shows the hour ('+h+'). ';
  if(m%5===0){ n=m/5||12; s+='The long hand points to '+n+(m? ', and '+n+' × 5 = '+m+' minutes. ':', so it is exactly on the hour. '); }
  else s+='The long hand is '+m+' minutes past the 12. ';
  if(m>=40) s+='(The short hand is almost at '+nextH(h)+', but the hour is still '+h+'.) ';
  return s;
}
function wordsText(tm,lv){ var m=MM(tm); var s='In words: <b>'+sayL(tm,lv)+'</b>'; if(m>30) s+=' (after half past we count the minutes <i>to</i> the next hour)'; return s+'. '; }
function WK(parts){ return parts; }

/* ---------- item builders ---------- */
function typeItem(o){ o.kind='type'; return o; }
function choiceItem(o){ o.kind='choice'; return o; }
function clockPrompt(tm){ return '<div class="tt-prompt">'+clock(tm)+'<div class="tt-ptxt">What time is it?<span class="tt-clue">'+clue(tm)+'</span></div></div>'; }
function clockOptions(r,tm){
  var h=H12(tm)%12, m=MM(tm), c=[], key=function(x){return (Math.floor(x/60)%12)+':'+(x%60);}, seen={}; seen[key(tm)]=1;
  var cand=[ ((Math.round(m/5)%12)*60)+(h*5)%60, h*60+(60-m)%60, ((h+1)%12)*60+m, ((h+11)%12)*60+m, h*60+(m+30)%60, ((h+1)%12)*60+(60-m)%60, ((h+11)%12)*60+(60-m)%60 ];
  cand=r.shuffle(cand.slice(0,4)).concat(cand.slice(4));
  cand.forEach(function(x){ var d=Math.min(angDiff((Math.floor(x/60)%12)*30+(x%60)*.5,(H12(tm)%12)*30+m*.5),999); if(!seen[key(x)] && c.length<3 && (d>=14||x%60!==m)){ seen[key(x)]=1; c.push(x); } });
  var all=r.shuffle([tm].concat(c)), ix=all.indexOf(tm);
  return {opts:all.map(function(x){ return clock(x); }), correct:ix, cls:''};
}

/* ---------- the 14 exercises ---------- */
var GEN={};
GEN[1]=function(r,lv){ return pickTimes(r,lv,N_PER,{special:true}).map(function(tm){ return typeItem({
  prompt:clockPrompt(tm), ph:'e.g. '+dig(tm).replace(/\d+:\d+/,'7:10'), check:chkDig(tm), show:dig(tm),
  worked:handsText(tm)+'So the time is '+H12(tm)+':'+pad2(MM(tm))+'. It is '+clue(tm).replace(/^at /,'').replace(/^in the /,'in the ')+', so we write <b>'+dig(tm)+'</b>.'}); }); };
GEN[2]=function(r,lv){ return pickTimes(r,lv,N_PER,{special:true}).map(function(tm){
  var ap=lv==='hard'&&MM(tm)!==0&&MM(tm)%5!==0&&r.next()<.5?0:0;
  return typeItem({prompt:clockPrompt(tm), ph:'e.g. ten past seven', check:chkWords(tm,lv==='hard'), show:sayL(tm,lv),
  worked:handsText(tm)+wordsText(tm,lv)+'(You may add '+clue(tm)+'.)'}); }); };
GEN[3]=function(r,lv){ return pickTimes(r,lv,N_PER,{special:true}).map(function(tm){ return typeItem({
  prompt:'<div class="tt-prompt"><div class="tt-big">'+dig(tm)+'</div><div class="tt-ptxt">Say it in words.</div></div>', ph:'e.g. ten past seven', check:chkWords(tm,false), show:sayL(tm,lv),
  worked:'Minutes 1–30: we say <i>past</i> the hour. Minutes 31–59: we say <i>to</i> the next hour. '+wordsText(tm,lv)}); }); };
GEN[4]=function(r,lv){ return pickTimes(r,lv,N_PER,{special:true}).map(function(tm){ return typeItem({
  prompt:'<div class="tt-prompt"><div class="tt-ptxt"><span class="tt-big" style="font-size:24px">'+sayL(tm,lv)+'</span><span class="tt-clue">'+(tm===0||tm===720?'':clue(tm))+'</span></div></div>', ph:'e.g. 7:10 pm', check:chkDig(tm), show:dig(tm),
  worked:'<i>Past</i>: the minutes come after the hour. <i>To</i>: the minutes are left until the next hour, so take them away from 60. '+(MM(tm)>30?'Here: '+(60-MM(tm))+' to '+nextH(H12(tm))+' means '+H12(tm)+':'+pad2(MM(tm))+'. ':'')+'It is '+clue(tm)+', so write <b>'+dig(tm)+'</b>.'}); }); };
GEN[5]=function(r,lv){ return pickTimes(r,lv,N_PER,{special:true}).map(function(tm){ var co=clockOptions(r,tm); return choiceItem({
  prompt:'<div class="tt-prompt"><div class="tt-ptxt">Which clock shows <b>'+sayL(tm,lv)+'</b>?'+(tm===0||tm===720?'':'<span class="tt-clue">'+clue(tm)+'</span>')+'</div></div>', opts:co.opts, correct:co.correct, grid:true, show:sayL(tm,lv),
  worked:'<b>'+sayL(tm,lv)+'</b> = '+H12(tm)+':'+pad2(MM(tm))+'. The short hand is near the '+H12(tm)+(MM(tm)>=30?' (it has moved on, past the half):':':')+' the long hand points to '+(MM(tm)%5===0?(MM(tm)/5||12):'about '+Math.round(MM(tm)/5||12))+'.'}); }); };
GEN[6]=function(r,lv){ return pickTimes(r,lv,N_PER,{special:true}).map(function(tm){ var co=clockOptions(r,tm); return choiceItem({
  prompt:'<div class="tt-prompt"><div class="tt-ptxt">Which clock shows <span class="tt-big" style="font-size:26px">'+dig(tm)+'</span> ?</div></div>', opts:co.opts, correct:co.correct, grid:true, show:dig(tm),
  worked:'The hour is '+H12(tm)+' (short hand'+(MM(tm)>=40?': it is almost at '+nextH(H12(tm))+' but the hour is still '+H12(tm):'')+'). The minutes are '+MM(tm)+(MM(tm)%5===0?' = '+(MM(tm)/5||12)+' on the clock (long hand).':' (long hand, between two numbers).')}); }); };
GEN[7]=function(r,lv){ return pickTimes(r,lv,N_PER,{not0:true}).map(function(tm){
  var s=say(tm);
  return typeItem({prompt:'<div class="tt-prompt"><div class="tt-ptxt">Say it another way:<br><span class="tt-big" style="font-size:24px">'+s+'</span></div></div>', ph:'type another way', show:alt(tm,s),
  check:function(raw){ var p=parseWords(raw); if(!p) return {ok:false,msg:'I cannot read that. Write it like: thirty minutes past seven.'};
    if(!eqTime(p,tm)) return {ok:false,msg:'That is a different time. Check it again.'};
    var a=raw.toLowerCase().replace(/[^a-z0-9]/g,''), b=s.replace(/[^a-z0-9]/g,'');
    if(a===b||a===('itis'+b)) return {ok:true,same:true,msg:'Same words! Say it a different way.'}; return {ok:true}; },
  worked:'We can say the same time in different ways: <b>'+s+'</b> = <b>'+alt(tm,s)+'</b>.'}); }); };
function alt(tm,s){ var h=H12(tm), m=MM(tm); if(m===30) return 'thirty minutes past '+N0[h]; if(m===15) return 'fifteen minutes past '+N0[h]; if(m===45) return 'fifteen minutes to '+N0[nextH(h)];
  if(m<30) return N0[h]+' '+(m<10?'oh '+N0[m]:nw(m)); return nw(60-m)+(60-m===1?' minute':' minutes')+' to '+N0[nextH(h)]; }
// am or pm
var AMPM=[
 ['You wake up at {t}.','am',[5.5,8]],['You have breakfast at {t}.','am',[6.5,9]],['The first lesson starts at {t}.','am',[8,9.5]],['The school bus arrives at {t}.','am',[7,8.5]],
 ['The sun rises at {t}.','am',[5,7]],['Morning break starts at {t}.','am',[10,11.5]],['Your dad leaves for work at {t}.','am',[6.5,8.5]],['The market opens at {t}.','am',[6,9]],
 ['You have lunch at {t}.','pm',[12,14]],['School finishes at {t}.','pm',[13,15.5]],['You do your homework at {t}.','pm',[16,19]],['You have dinner at {t}.','pm',[18,20.5]],
 ['Your favourite programme starts at {t}.','pm',[19,21.5]],['You go to bed at {t}.','pm',[21,23.5]],['Football training starts at {t}.','pm',[16,18]],['The sun sets at {t}.','pm',[17,19.5]],
 ['The shop closes at {t}.','pm',[17,21]],['The evening news starts at {t}.','pm',[19,21]],['You get home from school at {t}.','pm',[14,17]],['The cinema shows the last film at {t}.','pm',[20,22.5]]];
GEN[8]=function(r,lv){ var pool=minutesPool(lv), items=[], used={}; var specials=lv==='hard'?[['The New Year fireworks start at {t}.','am',0],['The night shift starts at {t}.','am',0],['The school canteen opens at {t}.','pm',750]]:[];
  var order=r.shuffle(AMPM);
  order.slice(0,N_PER-(lv==='hard'?2:0)).forEach(function(a){ var lo=Math.ceil(a[2][0]*60), hi=Math.floor(a[2][1]*60), tm; var g=0;
    do{ tm=r.int(lo,hi); if(pool) tm=Math.round(tm/(lv==='easy'?15:5))*(lv==='easy'?15:5); else if(r.next()<.15) tm=Math.round(tm/15)*15; g++; }while((tm<lo||tm>hi||(a[1]==='am'&&tm>=720)||(a[1]==='pm'&&(tm<720||tm>=1440)))&&g<50);
    if(a[1]==='pm'&&tm<720) tm+=720; if(tm>=1440) tm=1439;
    if(a[1]==='am'&&tm>=720) tm-=720;
    var real=a[1]==='pm'&&tm<720?tm+720:tm; items.push({s:a[0],tm:real}); });
  if(lv==='hard'){ items.splice(6,0,{s:specials[0][0],tm:0},{s:specials[1][0],tm:0}); items.splice(13,0,{s:specials[2][0].replace('opens','opens for lunch'),tm:750}); items=items.slice(0,N_PER); }
  items=items.slice(0,N_PER);
  return items.map(function(it){ var tm=it.tm, t=H12(tm)+':'+pad2(MM(tm)), sent=it.s.replace('{t}','<b>'+t+' ___</b>');
    return choiceItem({prompt:'<div class="tt-prompt"><div class="tt-ptxt">'+sent+'</div></div>', opts:['am','pm'], correct:PER(tm)==='am'?0:1, show:PER(tm),
      worked:'am = from midnight to noon (morning). pm = from noon to midnight (afternoon, evening, night). '+it.s.replace('{t}',t).replace(/\.$/,'')+(tm===0?' — 12:00 am is midnight.':tm===720?' — 12:00 pm is noon.':' — so it is <b>'+PER(tm)+'</b>.')}); }); };
GEN[9]=function(r,lv){ return pickTimes(r,lv,N_PER,{special:true}).map(function(tm){ var spoken=sayL(tm,lv)+(tm===0||tm===720?'':' '+clue(tm));
  return typeItem({listen:spoken,prompt:'', ph:'e.g. '+'7:10 pm', check:chkDig(tm), show:dig(tm),
  worked:'You hear: <i>“'+spoken+'”</i>. Write the time with digits and am or pm: <b>'+dig(tm)+'</b>.'}); }); };
GEN[10]=function(r,lv){ var fm=['dig','words','clock'];
  return pickTimes(r,lv,N_PER,{not0:lv!=='hard'}).map(function(tm){
    var h=H12(tm),m=MM(tm),dh,dm;
    if(m!==0&&m!==30&&r.next()<.6){ dh=h; dm=60-m; } else if(m===0||m===30){ dh=nextH(h); dm=m; } else { dh=nextH(h); dm=m; }
    var dtm=(dh%12)*60+dm+(PER(tm)==='pm'?720:0);
    var ft=r.shuffle(fm), fo=r.pick(fm);
    function show(x,f){ return f==='dig'?'<span>'+dig(x)+'</span>':f==='words'?'<span style="font-size:15px;line-height:1.2">'+say(x)+'</span>':clock(x); }
    var arr=[{h:show(tm,ft[0]),odd:0},{h:show(tm,ft[1]),odd:0},{h:show(tm,ft[2]),odd:0},{h:show(dtm,fo),odd:1}]; arr=r.shuffle(arr);
    return choiceItem({prompt:'<div class="tt-prompt"><div class="tt-ptxt">Three of these show the <b>same time</b>. Which one is different?</div></div>', opts:arr.map(function(a){return a.h;}), correct:arr.findIndex(function(a){return a.odd;}), grid:true, show:'the odd one',
      worked:'Work out each one. Here three of them are <b>'+dig(tm)+'</b> ('+say(tm)+'), and one is <b>'+dig(dtm)+'</b>. The different one is the odd one out.'}); }); };
var STAGES=[
 {n:'Your school day',w:[8,14.5],ev:['Maths','Break','English','Physics','History','Lunch','Chemistry','Sports','Biology','Computing']},
 {n:'Tashkent train station',w:[6,22],ev:['Samarkand train','Bukhara train','Andijan train','Namangan train','Khiva train','Karshi train']},
 {n:'Cinema today',w:[12,22],ev:['Cartoon','Comedy','Football film','Adventure','Horror film','Space film']},
 {n:'Sports club',w:[16,20.5],ev:['Football','Swimming','Tennis','Chess club','Basketball','Gym']}];
GEN[11]=function(r,lv){ var out=[];
  for(var k=0;k<N_PER;k++){ var st=STAGES[k%4], lo=st.w[0]*60, hi=st.w[1]*60, tms=[], g=0;
    var step=lv==='easy'?30:lv==='medium'?5:1; var evs=r.shuffle(st.ev).slice(0,4);
    while(tms.length<4&&g++<400){ var tm=Math.round(r.int(lo,hi)/(lv==='hard'?1:(lv==='easy'?15:5)))*(lv==='hard'?1:(lv==='easy'?15:5)); if(lv==='easy'&&MM(tm)%30!==0&&MM(tm)!==15&&MM(tm)!==45) continue; if(tms.every(function(x){return Math.abs(x-tm)>=25;})) tms.push(tm); }
    if(tms.length<4){ tms=[lo,lo+50,lo+110,lo+170]; } tms.sort(function(a,b){return a-b;});
    var tbl='<table class="tt-tbl">'+evs.map(function(e,i){ return '<tr><td>'+e+'</td><td>'+dig(tms[i])+'</td></tr>'; }).join('')+'</table>';
    var a=r.int(0,3), b; do{ b=r.int(0,3); }while(b===a);
    var lo2=Math.min(a,b), hi2=Math.max(a,b), mins=tms[hi2]-tms[lo2];
    var it;
    if(lv==='hard') it=typeItem({prompt:'<div class="tt-ptxt"><b>'+st.n+'</b></div>'+tbl+'<div class="tt-ptxt">How long is it from <b>'+evs[lo2]+'</b> to <b>'+evs[hi2]+'</b>?</div>', ph:'e.g. 1 hour 45 minutes', check:chkDur(mins), show:durText(mins), worked:'Count from '+dig(tms[lo2])+' to '+dig(tms[hi2])+': '+durText(mins)+'.'});
    else if(lv==='medium') it=typeItem({prompt:'<div class="tt-ptxt"><b>'+st.n+'</b></div>'+tbl+'<div class="tt-ptxt">Say the time of <b>'+evs[a]+'</b> in words.</div>', ph:'e.g. ten past seven', check:chkWords(tms[a],false), show:say(tms[a]), worked:'Find <b>'+evs[a]+'</b> in the table: '+dig(tms[a])+'. In words: <b>'+say(tms[a])+'</b>.'});
    else it=typeItem({prompt:'<div class="tt-ptxt"><b>'+st.n+'</b></div>'+tbl+'<div class="tt-ptxt">What time is <b>'+evs[a]+'</b>? Write it with digits and am or pm.</div>', ph:'e.g. 7:10 pm', check:chkDig(tms[a]), show:dig(tms[a]), worked:'Find <b>'+evs[a]+'</b> in the table and read the time: <b>'+dig(tms[a])+'</b>.'});
    out.push(it); }
  return out; };
GEN[12]=function(r,lv){ var out=[];
  if(lv==='hard'){ var T=pickTimes(r,'hard',N_PER*2,{not0:false}).filter(function(x){return x>=360&&x<=1200;});
    for(var i=0;i<N_PER;i++){ var s=T[i], d=r.int(25,290); var ev=r.pick(['The film','The football match','The lesson','The concert','The exam','The train journey']); var verb=ev==='The train journey'?['leaves','arrives']:['starts','finishes'];
      out.push(typeItem({prompt:'<div class="tt-ptxt">'+ev+' '+verb[0]+' at <b>'+dig(s)+'</b> and '+(verb[1]==='arrives'?'':'')+verb[1]+' at <b>'+dig(s+d)+'</b>.<br>How long is it?</div>', ph:'e.g. 1 hour 45 minutes', check:chkDur(d), show:durText(d), worked:'From '+dig(s)+' to '+dig(s+d)+': '+durText(d)+'.'})); }
    return out; }
  var pool=minutesPool(lv), T2=pickTimes(r,lv,N_PER,{});
  var DUR=lv==='easy'?[15,30,45,60,90,120]:[10,20,25,35,40,50,70,80,100,130];
  T2.forEach(function(s,i){ var d=r.pick(DUR), back=lv==='medium'&&i%3===2; var tm=back?s-d:s+d; if(tm<0||tm>=1440){ back=!back; tm=back?s-d:s+d; if(tm<0||tm>=1440){ tm=s; d=0; } }
    var when=durText(d);
    out.push(typeItem({prompt:'<div class="tt-ptxt">It is <b>'+dig(s)+'</b>. What time '+(back?'was it <b>'+when+' ago</b>?':'will it be in <b>'+when+'</b>?')+'</div>', ph:'e.g. 7:10 pm', check:chkDig(tm), show:dig(tm),
      worked:'Start at '+dig(s)+' and '+(back?'go back ':'go on ')+when+': <b>'+dig(tm)+'</b>. Watch out when you pass 12: noon and midnight change am and pm.'})); });
  return out; };
GEN[13]=function(r,lv){ var ts=pickTimes(r,lv,N_PER,{not0:true,special:false}), out=[];
  ts.forEach(function(tm,i){ var h=H12(tm), m=MM(tm), type, wh, wm, wp=PER(tm);
    var types=lv==='easy'?['half','qpast','qto','ampm']:lv==='medium'?['to','past','half','qto','ampm']:['to','past','ampm','to','past'];
    type=types[i%types.length];
    if(m===30) type='half'; else if(m===15) type=lv==='hard'?'past':'qpast'; else if(m===45) type=lv==='hard'?'to':'qto'; else if(m<30&&(type==='half'||type==='qpast'||type==='qto')) type='past'; else if(m>30&&(type==='half'||type==='qpast'||type==='qto')) type='to';
    if(type==='to'&&m<30) type='past'; if(type==='past'&&m>30) type='to';
    if(type==='half'){ wh=nextH(h); wm=30; }
    else if(type==='qpast'){ wh=h; wm=45; }
    else if(type==='qto'){ wh=nextH(h); wm=15; }
    else if(type==='to'){ wh=nextH(h); wm=60-m; }
    else if(type==='past'){ wh=h; wm=60-m; }
    else { wh=h; wm=m; wp=PER(tm)==='am'?'pm':'am'; }
    if(type==='ampm'&&m%1===0){} 
    var wrong=wh+':'+pad2(wm)+' '+wp, sentence=say(tm)+(type==='ampm'?' '+clue(tm):'');
    out.push(typeItem({prompt:'<div class="tt-ptxt">A student wrote:<br><b>“'+sentence+'” = '+wrong+'</b><br>That is wrong. Write the correct time.</div>', ph:'e.g. 7:10 pm', check:chkDig(tm), show:dig(tm),
      worked:(type==='ampm'?'The hour and minutes are right, but it is '+clue(tm)+', so it must be <b>'+PER(tm)+'</b>: <b>'+dig(tm)+'</b>.':'<b>'+say(tm)+'</b> is <b>'+dig(tm)+'</b>. The student mixed up <i>past</i> and <i>to</i> (or the hour), so '+wrong+' is wrong.')})); });
  return out; };
// prepositions
var PREP={
 easy:{opts:['at','in','on'],T:[['The lesson starts ___ {t}.','at'],['I wake up ___ {t}.','at'],['We have lunch ___ {t}.','at'],['The film begins ___ {t}.','at'],['The bus leaves ___ {t}.','at'],
   ['I do my homework ___ the evening.','in'],['I have breakfast ___ the morning.','in'],['My brother plays football ___ the afternoon.','in'],['We go to bed ___ night.','at'],['Meet me ___ noon.','at'],['The fireworks start ___ midnight.','at'],
   ['The party is ___ Saturday.','on'],['We have English ___ Monday.','on'],['I play chess ___ Friday evening.','on'],['The test is ___ Tuesday morning.','on'],['I read a book ___ the evening.','in']]},
 medium:{opts:['at','in','by','on'],T:[['The train leaves ___ 20 minutes.','in'],['Be home ___ {t} at the latest.','by'],['I will call you ___ five minutes.','in'],['Hand in your homework ___ {t}.','by'],['Dinner is ___ {t}.','at'],
   ['The shop opens ___ the morning.','in'],['The match starts ___ half past seven.','at'],['I must finish this ___ {t}.','by'],['We have a quiz ___ Wednesday at {t}.','on'],['The bell rings ___ quarter to nine.','at'],
   ['See you ___ an hour.','in'],['I arrive ___ ten past six.','at'],['It gets dark ___ the evening.','in'],['Please be ready ___ {t}.','by'],['The lesson ends ___ {t}.','at'],['The shop is quiet ___ night.','at']]},
 hard:{opts:['for','since','until','by','in','at'],T:[['I have been waiting ___ {t}.','since'],['We waited ___ two hours.','for'],['Stay here ___ I come back.','until'],['Send it ___ midnight at the latest.','by'],['The bus leaves ___ ten minutes.','in'],
   ['She has been asleep ___ {t}.','since'],['I will wait ___ {t}, then I will go.','until'],['The film lasts ___ 90 minutes.','for'],['Finish the test ___ {t}.','by'],['He has been studying ___ three hours.','for'],
   ['The shop is closed ___ {t}.','until'],['We have been here ___ the morning.','since'],['It starts ___ half an hour.','in'],['The bell rings ___ five to eight.','at'],['I have not eaten ___ breakfast.','since'],['Wait ___ ten minutes, please.','for']]}};
GEN[14]=function(r,lv){ var P=PREP[lv], out=[], times=pickTimes(r,lv,N_PER,{not0:false}), seen={}, k=0, safety=0;
  while(out.length<N_PER&&safety++<400){ var t=P.T[k%P.T.length], tm=times[out.length]; k++;
    var s=t[0].replace('{t}',lv==='hard'?'<b>'+dig(tm)+'</b>':'<b>'+dig(tm)+'</b>');
    if(!/\{t\}/.test(t[0])&&seen[t[0]]) continue; if(seen[s]) continue; seen[s]=1;
    out.push(choiceItem({prompt:'<div class="tt-prompt"><div class="tt-ptxt">'+s.replace('___','<b>___</b>')+'</div></div>', opts:P.opts, correct:P.opts.indexOf(t[1]), show:t[1],
      worked:{at:'<b>at</b> + a clock time or noon/midnight.',in:'<b>in</b> + a part of the day (in the morning) or a time from now (in 20 minutes).',on:'<b>on</b> + a day (on Saturday).',by:'<b>by</b> = not later than.',for:'<b>for</b> + how long.',since:'<b>since</b> + the start point.',until:'<b>until</b> = up to that time.'}[t[1]]})); }
  return out; };
var EX=[
 null,
 {t:'Read the clock: digital',d:'Look at the clock and write the time with digits and am or pm.'},
 {t:'Read the clock: words',d:'Look at the clock and say the time in words.'},
 {t:'Digital to words',d:'7:10 pm becomes ten past seven.'},
 {t:'Words to digital',d:'ten past seven in the evening becomes 7:10 pm.'},
 {t:'Words to clock',d:'Read the time in words, then pick the right clock.'},
 {t:'Digital to clock',d:'Read the digits, then pick the right clock.'},
 {t:'Say it two ways',d:'Half past five is also thirty minutes past five.'},
 {t:'am or pm?',d:'Choose am or pm from what is happening.'},
 {t:'Listen and type',d:'Listen to the time and type it with digits.'},
 {t:'Odd one out',d:'Three show the same time. Find the different one.'},
 {t:'Timetable',d:'Read times from a timetable.'},
 {t:'How long? What time?',d:'Add or take away minutes and hours.'},
 {t:'Fix the mistake',d:'A student got it wrong. Write the right time.'},
 {t:'at, by, in, for, since',d:'Choose the right word for time sentences.'}];
