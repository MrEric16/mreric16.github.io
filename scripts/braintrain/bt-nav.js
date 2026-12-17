/* Brain Train: bottom bar (Study home + this page's own section) and one-tap mode chips. Links stay inside Brain Train. */
(function(){
  var file = (location.pathname.split('/').pop() || '').toLowerCase();
  var SECTION = {
    'bt-reading.html':['Study','braintrain.html#study'], 'bt-listening.html':['Study','braintrain.html#study'],
    'bt-speaking.html':['Study','braintrain.html#study'], 'bt-amendments.html':['Study','braintrain.html#study'],
    'bt-writing-hub.html':['Study','braintrain.html#study'], 'bt-languages.html':['Study','braintrain.html#study'],
    'bt-grammar.html':['Grammar','braintrain.html#grammar-hub'], 'bt-telling-time.html':['Grammar','braintrain.html#grammar-hub'],
    'bt-vocabulary.html':['Vocabulary','braintrain.html#vocab-hub'], 'bt-collocations.html':['Vocabulary','braintrain.html#vocab-hub'],
    'bt-wordforms.html':['Vocabulary','braintrain.html#vocab-hub'],
    'bt-connections.html':['Play','braintrain.html#play'], 'bt-spellingbee.html':['Play','braintrain.html#play'], 'bt-globe.html':['Play','braintrain.html#play'],
    'bt-writing.html':['Writing','bt-writing-hub.html'], 'bt-writing-models.html':['Writing','bt-writing-hub.html'],
    'bt-writing-band9.html':['Writing','bt-writing-hub.html']
  };
  var NOBAR = {'bt-book.html':1};
  if (!NOBAR[file]) {
    var sec = SECTION[file];
    var css = document.createElement('style');
    css.textContent =
      '#nbar{position:fixed;left:0;right:0;bottom:0;z-index:50;display:flex;justify-content:center;background:var(--card,#fff);border-top:1px solid var(--line,rgba(0,0,0,.12));padding:0 6px calc(env(safe-area-inset-bottom,0px));box-shadow:0 -2px 10px rgba(0,0,0,.06);}' +
      '#nbar a{flex:1 1 0;max-width:200px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;height:46px;text-decoration:none;color:var(--ink-soft,#666);font:700 11px/1.1 Nunito,-apple-system,Segoe UI,Roboto,sans-serif;}' +
      '#nbar a:active{background:rgba(127,127,127,.15);}#nbar svg{width:20px;height:20px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;}' +
      'body{padding-bottom:calc(52px + env(safe-area-inset-bottom,0px)) !important;}body.rd-on #nbar{display:none}body.rd-on{padding-bottom:0 !important}' +
      '.nb-modes{display:flex;gap:6px;margin:0 0 12px;}' +
      '.nb-modes a{flex:1 1 0;text-align:center;padding:9px 4px;border-radius:12px;background:var(--card,#fff);color:var(--ink-soft,#666);font:800 13px/1.15 Nunito,-apple-system,Segoe UI,Roboto,sans-serif;text-decoration:none;}' +
      '.nb-modes a.on{background:var(--coral,#c0392b);color:#fff;}@media print{#nbar{display:none}body{padding-bottom:0 !important}}';
    document.head.appendChild(css);
    var ICON = {
      home:'<svg viewBox="0 0 24 24"><path d="M3 11l9-8 9 8"/><path d="M5 10v10h5v-6h4v6h5V10"/></svg>',
      sec:'<svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h10"/></svg>'
    };
    var build = function(){
      if (document.getElementById('nbar')) return;
      var n = document.createElement('nav'); n.id = 'nbar'; n.setAttribute('aria-label','Quick navigation');
      var h = '<a href="braintrain.html#study">' + ICON.home + 'Study</a>';
      if (sec && sec[1] !== 'braintrain.html#study') h += '<a href="' + sec[1] + '">' + ICON.sec + sec[0] + '</a>';
      n.innerHTML = h; document.body.appendChild(n);
    };
    if (document.body) build(); else document.addEventListener('DOMContentLoaded', build);
  }
  var MODES = {
    'bt-vocabulary.html':[['Learn','#learn'],['Word → meaning','#w2m'],['Meaning → word','#m2w'],['Saved','#saved']],
    'bt-collocations.html':[['Gap','#gap'],['Meaning → phrase','#m2p'],['Phrase → meaning','#p2m'],['Browse','#browse']],
    'bt-wordforms.html':[['Choose','#choose'],['Type','#type'],['Families','#families']],
    'bt-listening.html':[['Section 1','#S1'],['Section 2','#S2'],['Section 3','#S3'],['Section 4','#S4']],
    'bt-speaking.html':[['Part 1','#p1'],['Part 2','#p2'],['Part 3','#p3']]
  };
  var M = MODES[file];
  if (M){
    var app = null, busy = false;
    var place = function(){
      app = app || document.getElementById('app'); if (!app || busy) return;
      var h = location.hash, cur = null; M.forEach(function(m){ if (m[1] === h) cur = m; });
      var ex = app.querySelector('.nb-modes');
      if (!cur){ if (ex) ex.remove(); return; }
      if (ex) return;
      var bl = app.querySelector('.back-link'); if (!bl) return;
      busy = true;
      bl.insertAdjacentHTML('afterend', '<div class="nb-modes">' + M.map(function(m){ return '<a href="' + m[1] + '"' + (m === cur ? ' class="on"' : '') + '>' + m[0] + '</a>'; }).join('') + '</div>');
      busy = false;
    };
    document.addEventListener('click', function(e){
      var a = e.target.closest && e.target.closest('.nb-modes a'); if (!a) return;
      e.preventDefault(); if (a.classList.contains('on')) return;
      location.replace(location.pathname + location.search + a.getAttribute('href'));
    });
    var start = function(){ app = document.getElementById('app'); if (!app) return; new MutationObserver(place).observe(app, {childList:true}); place(); };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
    window.addEventListener('hashchange', function(){ setTimeout(place, 0); });
  }
})();
