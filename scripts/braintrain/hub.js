/* ===== Brain Train hub: tiles, sub-hubs and a router that only knows the Study routes. Unknown routes fall back to the hub. ===== */
function tileHtml(name, iconName, url){
  return `<a class="sport-hub-tile" href="${url}" data-cat="language" style="background:${hexToRgba('#85389F', 0.14)}">
    <span class="name"><span class="hub-icon" style="color:var(--f-des)">${icon(iconName)}</span> ${escapeHtml(name)}</span>
  </a>`;
}
var STUDY_TILES = [
  ['Grammar', 'checkDouble', '#grammar-hub'], ['Vocabulary', 'book', '#vocab-hub'],
  ['Reading', 'book', 'reading.html'], ['Listening', 'headphones', 'listening.html'],
  ['Speaking', 'mic', 'speaking.html'], ['Learn a Language', 'chatBubble', 'languages.html'],
  ['Writing', 'pencil', 'writing-hub.html'], ['Timer', 'hourglass', '#mock-timer'],
  ['Amendments', 'bookmark', 'amendments.html']
];
var PLAY_TILES = /*PLAY_TILES*/[];
function btRecentHtml(){
  let r = []; try{ r = JSON.parse(localStorage.getItem('bt_recent') || '[]'); }catch(e){}
  r = r.filter(x => x && x.n && x.u).slice(0, 4);
  if(!r.length) return '';
  return '<div class="bt-recent"><b>Recent</b>' + r.map(x => '<a href="' + escapeHtml(x.u) + '">' + escapeHtml(x.n) + '</a>').join('') + '</div>';
}
/* remember the last 4 games / study tools opened (same as the app) */
document.addEventListener('click', function(e){
  try{
    var a = e.target.closest && e.target.closest('a.sport-hub-tile[data-cat]'); if(!a) return;
    var u = a.getAttribute('href') || '', n = (a.querySelector('.name') || a).textContent.replace(/\s+/g, ' ').trim();
    if(!u || !n || /-hub$|^#word-match$|^#irregular-verbs$|^#play$|^#study$/.test(u)) return;
    var r = JSON.parse(localStorage.getItem('bt_recent') || '[]').filter(function(x){ return x && x.u !== u; });
    r.unshift({n: n, u: u}); localStorage.setItem('bt_recent', JSON.stringify(r.slice(0, 4)));
  }catch(err){}
}, true);
/* Train Your Brain, two sides: Study (first, default) and Play */
function viewHub(play){
  let t;
  if(play){
    t = PLAY_TILES.map(x => sportsTileHtml({ name: x.n, emoji: icon(x.i), url: x.u, internal: true, sameTab: true, cat: x.c }));
  } else {
    t = STUDY_TILES.map(x => tileHtml(x[0], x[1], x[2]));
    if(t.length % 2 === 1) t.splice(t.length - 1, 0, '<span aria-hidden="true"></span>');   // Amendments stays bottom-right
  }
  return `<section style="padding-top:14px;">
      <div class="section-head"><span class="emoji">${icon('globe')}</span><h2>Train Your Brain</h2></div>
      <div class="hub-seg" role="tablist">
        <a href="#study" role="tab" aria-selected="${!play}" class="${play ? '' : 'on'}">Study</a>
        <a href="#play" role="tab" aria-selected="${play}" class="${play ? 'on' : ''}">Play</a>
      </div>
      ${btRecentHtml()}
      <div class="sport-hub-grid">${t.join('')}</div>
    </section>`;
}
function viewStudyHub(kind){
  const H = {
    'word-match': ['Word Match', 'scales', [['Synonym Match', 'equals', '#synonym-match-game'], ['Antonym Match', 'scales', '#antonym-match-game'], ['Idiom Match', 'chatBubble', '#idiom-match-game']]],
    'vocab-hub': ['Vocabulary', 'book', [['IELTS Vocabulary', 'book', 'vocabulary.html'], ['Vocabulary - Easier', 'book', 'book.html'], ['Vocabulary - Harder', 'book', 'book.html?b=harder'], ['Collocations and Phrasal Verbs', 'linkchain', 'collocations.html'], ['Word Forms', 'layers', 'wordforms.html'], ['Word Match', 'scales', '#word-match']]],
    'grammar-hub': ['Grammar', 'checkDouble', [['Grammar Practice', 'book', 'grammar.html'], ['Grammar Exercise Book', 'book', 'book.html?b=grammar'], ['Irregular Verbs', 'book', '#irregular-verbs']]]
  }[kind];
  const tiles = H[2].map(x => tileHtml(x[0], x[1], x[2])).join('');
  return `${kind === 'word-match' ? '<a class="back-link" href="#vocab-hub">← Back to Vocabulary</a>' : '<a class="back-link" href="#study">← Back to Train Your Brain</a>'}
    <section style="padding-top:14px;">
      <div class="section-head"><span class="emoji">${icon(H[1])}</span><h2>${H[0]}</h2></div>
      <div class="sport-hub-grid">${tiles}</div>
    </section>`;
}
/* segmented switchers under the back link (Synonym/Antonym/Idiom, Common/Uncommon/Practice) */
function segExtras(app, parts){
  const SW = {
    word: [['Synonym', '#synonym-match-game'], ['Antonym', '#antonym-match-game'], ['Idiom', '#idiom-match-game']],
    iv: [['Common', '#irregular-verbs/common'], ['Uncommon', '#irregular-verbs/uncommon'], ['Practice', '#irregular-verbs/practice']]
  };
  // End screens: an "Another game" button under "Play Again" (a random game, replaces the current history entry).
  if(/-game$/.test(parts[0] || '') && !app.querySelector('.bt-other')){
    const pa = Array.from(app.querySelectorAll('button')).filter(b => /^play again$/i.test(b.textContent.trim()))[0];
    if(pa) pa.insertAdjacentHTML('afterend', '<a href="#" class="fg-start-btn bt-other" style="display:block;text-align:center;text-decoration:none;margin-top:10px;background:var(--cream-2);color:var(--ink);box-shadow:none;">Another game</a>');
  }
  let set = null, cur = '';
  if(/^(synonym|antonym|idiom)-match-game$/.test(parts[0] || '')){ set = SW.word; cur = '#' + parts[0]; }
  else if(parts[0] === 'irregular-verbs' && parts[1]){ set = SW.iv; cur = '#irregular-verbs/' + parts[1]; }
  if(!set) return;
  const bl = app.querySelector('.back-link'); if(!bl || app.querySelector('.bt-sw')) return;
  bl.insertAdjacentHTML('afterend', '<div class="hub-seg bt-sw" role="tablist">' + set.map(x => '<a href="' + x[1] + '" role="tab"' + (x[1] === cur ? ' class="on" aria-selected="true"' : '') + '>' + x[0] + '</a>').join('') + '</div>');
}
document.addEventListener('click', function(e){
  const a = e.target.closest && e.target.closest('.bt-other'); if(!a) return;
  e.preventDefault();
  const cur = location.hash;
  const opts = PLAY_TILES.filter(t => /^#[a-z0-9]+(-[a-z0-9]+)*-game$/.test(t.u) && t.u !== cur);
  if(!opts.length) return;
  location.replace(location.pathname + location.search + opts[Math.floor(Math.random() * opts.length)].u);
});
function renderRoute(){
  const app = document.getElementById('app');
  const parts = location.hash.replace(/^#/, '').split('/').filter(Boolean);
  if(mtActiveEmbeddedCleanup){ mtActiveEmbeddedCleanup(); mtActiveEmbeddedCleanup = null; }
  if(toolCleanup){ toolCleanup(); toolCleanup = null; }
  const noSwipe = parts[0] === 'arcade', noZoom = parts[0] === 'memory-game';
  document.documentElement.classList.toggle('mt-no-swipeback', noSwipe); document.body.classList.toggle('mt-no-swipeback', noSwipe);
  const vm = document.querySelector('meta[name="viewport"]');
  if(vm) vm.setAttribute('content', noZoom ? 'width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no' : 'width=device-width, initial-scale=1.0');
  document.documentElement.classList.toggle('mm-no-zoom', noZoom); document.body.classList.toggle('mm-no-zoom', noZoom);
  let html;
  if(GAME_VIEWS[parts[0]]) html = GAME_VIEWS[parts[0]](parts);
  else if(parts[0] === 'arcade' && parts[1] === 'chess') html = viewArcade('chess');
  else if(parts[0] === 'bt-checkers' && parts[1] && parts[2]){ btGameMode = parts[1] === 'human' ? 'human' : 'cpu'; btCheckersKamikaze = parts[2] === 'kamikaze'; html = viewBtGame('checkers'); }
  else if(parts[0] === 'bt-connect4' && parts[1]){ btGameMode = parts[1] === 'human' ? 'human' : 'cpu'; html = viewBtGame('connect4'); }
  else if(parts[0] === 'bt-corners' && parts[1]){ btGameMode = parts[1] === 'human' ? 'human' : 'cpu'; html = viewBtGame('corners'); }
  else if(parts[0] === 'bt-checkers' && parts[1]) html = viewBtCheckersVariantChoice(parts[1]);
  else if(parts[0] === 'bt-checkers') html = viewBtModeChoice('checkers');
  else if(parts[0] === 'bt-connect4') html = viewBtModeChoice('connect4');
  else if(parts[0] === 'bt-corners') html = viewBtModeChoice('corners');
  else if(parts[0] === 'word-match' || parts[0] === 'vocab-hub' || parts[0] === 'grammar-hub') html = viewStudyHub(parts[0]);
  else if(parts[0] === 'irregular-verbs' && parts[1] === 'practice') html = viewIrregularVerbsPractice();
  else if(parts[0] === 'irregular-verbs' && parts[1]) html = viewIrregularVerbsTable(parts[1]);
  else if(parts[0] === 'irregular-verbs') html = viewIrregularVerbsHub();
  else if(parts[0] === 'mock-timer') html = '<div class="tool" id="toolRoot"><div class="empty-card">Loading...</div></div>';
  else html = viewHub(parts[0] === 'play');
  app.innerHTML = html;
  window.scrollTo(0, 0);
  if(parts[0] === 'mock-timer'){ const tr = document.getElementById('toolRoot'); tr.innerHTML = ''; toolCleanup = TOOL_MOUNT['mock-timer'](tr); }
  /*POST_JS*/
  if(parts[0] === 'bt-checkers' && parts[1] && parts[2]){ wireBtGame('checkers'); }
  else if(parts[0] === 'bt-connect4' && parts[1]){ wireBtGame('connect4'); }
  else if(parts[0] === 'bt-corners' && parts[1]){ wireBtGame('corners'); }
  if(parts[0] === 'irregular-verbs' && parts[1] === 'practice'){ wireIrregularVerbsPractice(app); }
  else if(parts[0] === 'irregular-verbs' && parts[1]){ wireIrregularVerbsSearch(app); }
  segExtras(app, parts);
}
window.addEventListener('hashchange', renderRoute);
renderRoute();
