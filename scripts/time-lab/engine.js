/* ---------- time maths ---------- */
var N0=['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen'];
var TENS=['','','twenty','thirty','forty','fifty'];
var NUMW={}; N0.forEach(function(w,i){NUMW[w]=i;}); TENS.forEach(function(w,i){ if(w) NUMW[w]=i*10; }); NUMW['fourty']=40;
function H12(tm){ return (Math.floor(tm/60)%12)||12; }
function MM(tm){ return tm%60; }
function PER(tm){ return tm<720?'am':'pm'; }
function pad2(n){ return (n<10?'0':'')+n; }
function dig(tm){ return H12(tm)+':'+pad2(MM(tm))+' '+PER(tm); }
function nw(n){ if(n<20) return N0[n]; var u=n%10; return TENS[Math.floor(n/10)]+(u?'-'+N0[u]:''); }
function nextH(h){ return (h%12)+1; }
function say(tm,o){
  var h=H12(tm), m=MM(tm);
  if(m===0){ if(o&&o.special&&tm===0) return 'midnight'; if(o&&o.special&&tm===720) return 'noon'; return N0[h]+" o'clock"; }
  if(m===15) return 'quarter past '+N0[h];
  if(m===30) return 'half past '+N0[h];
  if(m===45) return 'quarter to '+N0[nextH(h)];
  if(m<30) return (m%5===0? nw(m) : nw(m)+' minute'+(m>1?'s':''))+' past '+N0[h];
  var r=60-m; return (r%5===0? nw(r) : nw(r)+' minute'+(r>1?'s':''))+' to '+N0[nextH(h)];
}
function clue(tm){
  if(tm===0) return 'at midnight'; if(tm===720) return 'at noon';
  if(tm<300) return 'at night'; if(tm<720) return 'in the morning';
  if(tm<1080) return 'in the afternoon'; if(tm<1260) return 'in the evening'; return 'at night';
}
function angDiff(a,b){ var d=Math.abs(a-b)%360; return d>180?360-d:d; }

/* ---------- reading what the student typed ---------- */
// digital: "7:10 pm", "7.10pm", "7:10 p.m.", "7 pm"
function parseDig(raw){
  var s=String(raw==null?'':raw).trim().toLowerCase().replace(/\s+/g,' ');
  var m=s.match(/^(\d{1,2}) ?[:.] ?(\d{2}) ?(?:([ap])\.? ?m\.?)?$/), h, mi, per=null;
  if(m){ h=+m[1]; mi=+m[2]; per=m[3]?m[3]+'m':null; }
  else { m=s.match(/^(\d{1,2}) ?([ap])\.? ?m\.?$/); if(!m) return null; h=+m[1]; mi=0; per=m[2]+'m'; }
  if(mi>59) return null;
  if(h>12||h<1) return {bad:true};
  return {h12:h,m:mi,period:per};
}
// words: "ten past seven", "20 to 6", "half past five in the evening", "five forty", "twelve noon", "midnight"
function parseWords(raw){
  var s=String(raw==null?'':raw).toLowerCase().replace(/[’`]/g,"'"), per=null;
  s=s.replace(/o'?\s?clock/g,' oclock ');
  s=s.replace(/\b(in the )?morning\b/g,function(){per='am';return ' ';})
     .replace(/\b(in the )?(afternoon|evening)\b/g,function(){per='pm';return ' ';})
     .replace(/\b(at |in the )?night\b/g,function(){per='night';return ' ';})
     .replace(/\bp\.? ?m\b\.?/g,function(){per='pm';return ' ';})
     .replace(/\ba\.? ?m\b\.?/g,function(){per='am';return ' ';});
  s=s.replace(/\b(it's|its|it is|the time is|time is|it|is|at|exactly|precisely|sharp|on the dot|the|about|around)\b/g,' ');
  s=s.replace(/[^a-z0-9 ]/g,' ').replace(/\s+/g,' ').trim();
  var t=s?s.split(' '):[];
  t=t.filter(function(w,i){ return !(w==='a' && (t[i+1]==='quarter'||t[i+1]==='minute')); });
  if(!t.length) return null;
  function res(h,m,p){ if(h<1||h>12||m<0||m>59) return null; return {h12:h,m:m,period:p!==undefined?p:per}; }
  if(t.indexOf('midnight')>-1 && t.length===1) return res(12,0,'am');
  if((t[0]==='noon'||t[0]==='midday') && t.length===1) return res(12,0,'pm');
  if(t.length===2 && (t[1]==='noon'||t[1]==='midday') && (t[0]==='twelve'||t[0]==='12')) return res(12,0,'pm');
  if(t.length===2 && t[1]==='midnight' && (t[0]==='twelve'||t[0]==='12')) return res(12,0,'am');
  // number at index i -> [value,len]
  function num(i){ var w=t[i]; if(w===undefined) return null;
    if(/^\d{1,2}$/.test(w)) return [+w,1];
    if(NUMW[w]===undefined) return null;
    var v=NUMW[w];
    if(v>=20 && v%10===0 && t[i+1] && NUMW[t[i+1]]!==undefined && NUMW[t[i+1]]>=1 && NUMW[t[i+1]]<=9) return [v+NUMW[t[i+1]],2];
    return [v,1];
  }
  function hour(i){ var n=num(i); if(!n||n[0]<1||n[0]>12) return null; return n; }
  function endAt(i){ return i===t.length; }
  var n,h,i;
  if(t[0]==='half'&&t[1]==='past'){ h=hour(2); return h&&endAt(2+h[1])?res(h[0],30):null; }
  if(t[0]==='quarter'&&(t[1]==='past'||t[1]==='to')){
    h=hour(2); if(!h||!endAt(2+h[1])) return null;
    return t[1]==='past'?res(h[0],15):res(h[0]===1?12:h[0]-1,45);
  }
  n=num(0);
  if(n){
    i=n[1]; if(t[i]==='minute'||t[i]==='minutes') i++;
    if((t[i]==='past'||t[i]==='to') && n[0]>=1 && n[0]<=59){
      h=hour(i+1); if(!h||!endAt(i+1+h[1])) return null;
      return t[i]==='past'?res(h[0],n[0]):res(h[0]===1?12:h[0]-1,60-n[0]);
    }
    if(n[0]>=1&&n[0]<=12){            // "five oclock"  /  "five forty"  /  "five oh five"
      var hv=n[0]; i=n[1];
      if(t[i]==='oclock'&&endAt(i+1)) return res(hv,0);
      if(t[i]==='oh'){ var o=num(i+1); if(o&&o[0]>=1&&o[0]<=9&&endAt(i+1+o[1])) return res(hv,o[0]); return null; }
      var mn=num(i); if(mn&&mn[0]>=10&&mn[0]<=59&&endAt(i+mn[1])) return res(hv,mn[0]);
    }
  }
  return null;
}
function eqTime(p,tm){
  if(!p||p.bad) return false;
  if(p.h12!==H12(tm)||p.m!==MM(tm)) return false;
  if(p.period==='am'||p.period==='pm') return p.period===PER(tm);
  if(p.period==='night') return clue(tm)==='at night'||tm===0;
  return true;
}
// "just after five", "nearly six", "almost half past four"
function approxOK(raw,tm){
  var s=String(raw).toLowerCase().replace(/[’`]/g,"'").trim();
  var m=s.match(/^(?:it'?s |it is )?(just after|just gone|just past|a little after|a bit after|a little past|a bit past|nearly|almost|just before|just under) (.+)$/);
  if(!m) return false;
  var after=/after|gone|past/.test(m[1]), p=parseWords(m[2])||parseWords(m[2]+' oclock');
  if(!p) return false;
  for(var d=1;d<=4;d++){ var base=((after?tm-d:tm+d)+1440)%1440; if(eqTime(p,base)) return true; }
  return false;
}
// durations: "1 hour 45 minutes", "1h45", "105 minutes", "an hour and a half", "1:45"
function parseDur(raw){
  var s=String(raw).toLowerCase().replace(/-/g,' ');
  Object.keys(NUMW).sort(function(a,b){return b.length-a.length;}).forEach(function(w){ s=s.replace(new RegExp('\\b'+w+'\\b','g'),' '+NUMW[w]+' '); });
  s=s.replace(/\s+/g,' ');
  s=s.replace(/(\d+) +(\d)\b(?! *(h|m))/g,function(x,a,b){ return (+a>=20&&+a%10===0&&+b<10)?String(+a+ +b):x; });
  s=s.replace(/\ban hour\b/g,'1 hour').replace(/\bhalf an hour\b/g,'30 minutes').replace(/\band a half\b/g,' 30 minutes ');
  var h=0,m=0,mm;
  if((mm=s.match(/(\d+) ?(?:h|hr|hrs|hour|hours)\b/))) h=+mm[1];
  if((mm=s.match(/(\d+) ?(?:m|min|mins|minute|minutes)\b/))) m=+mm[1];
  if(h===0&&m===0){ if((mm=s.trim().match(/^(\d+):(\d{2})$/))){ h=+mm[1]; m=+mm[2]; } else if((mm=s.trim().match(/^(\d+) ?h ?(\d+)$/))){ h=+mm[1]; m=+mm[2]; } else return null; }
  return h*60+m;
}

/* ---------- drawing a clock ---------- */
function clock(tm,o){
  o=o||{};
  var hd=o.hourDeg!=null?o.hourDeg:(H12(tm)%12)*30+MM(tm)*0.5, md=o.minDeg!=null?o.minDeg:MM(tm)*6;
  var s='<svg class="tt-clock" viewBox="-104 -104 208 208" role="img" aria-label="'+(o.label||'analogue clock')+'" xmlns="http://www.w3.org/2000/svg">';
  s+='<circle r="98" fill="var(--cream)" stroke="var(--ink)" stroke-width="5"/>';
  for(var i=0;i<60;i++){
    var a=i*6*Math.PI/180, big=i%5===0, r1=big?80:88, r2=94, sn=Math.sin(a), cs=-Math.cos(a);
    s+='<line x1="'+(r1*sn).toFixed(1)+'" y1="'+(r1*cs).toFixed(1)+'" x2="'+(r2*sn).toFixed(1)+'" y2="'+(r2*cs).toFixed(1)+'" stroke="var(--ink)" stroke-width="'+(big?3:1.2)+'" stroke-linecap="round"/>';
  }
  for(var n=1;n<=12;n++){
    var b=n*30*Math.PI/180;
    s+='<text x="'+(64*Math.sin(b)).toFixed(1)+'" y="'+(-64*Math.cos(b)).toFixed(1)+'" text-anchor="middle" dominant-baseline="central" font-family="Baloo 2,Nunito,sans-serif" font-weight="700" font-size="21" fill="var(--ink)">'+n+'</text>';
  }
  if(o.ghost){ s+='<g opacity=".38" stroke-dasharray="5 5"><line y2="-44" stroke="var(--teal)" stroke-width="8" stroke-linecap="round" transform="rotate('+o.ghost.h+')"/><line y2="-72" stroke="var(--teal)" stroke-width="4.5" stroke-linecap="round" transform="rotate('+o.ghost.m+')"/></g>'; }
  s+='<line class="hh" y2="-44" stroke="var(--ink)" stroke-width="8" stroke-linecap="round" transform="rotate('+hd+')"/>';
  s+='<line class="mh" y2="-72" stroke="var(--ink)" stroke-width="4.5" stroke-linecap="round" transform="rotate('+md+')"/>';
  if(o.handles){
    s+='<circle class="th" cx="0" cy="-44" r="'+(o.sel==='h'?13:10)+'" fill="var(--gold)" stroke="var(--ink)" stroke-width="2.5" transform="rotate('+hd+')"/>';
    s+='<circle class="tm" cx="0" cy="-72" r="'+(o.sel==='m'?13:10)+'" fill="var(--gold)" stroke="var(--ink)" stroke-width="2.5" transform="rotate('+md+')"/>';
  }
  s+='<circle r="6" fill="var(--ink)"/></svg>';
  return s;
}
