/* ===== StudyDesk hub: tiles, sub-hubs and a router that only knows the Study routes. Unknown routes fall back to the hub. ===== */
function hexToRgba(hex, alpha){
  const h = (hex || '').replace('#','');
  if(h.length !== 6) return `rgba(122,46,53,${alpha})`;
  return `rgba(${parseInt(h.slice(0,2),16)},${parseInt(h.slice(2,4),16)},${parseInt(h.slice(4,6),16)},${alpha})`;
}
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
function viewStudy(){
  const t = STUDY_TILES.map(x => tileHtml(x[0], x[1], x[2]));
  if(t.length % 2 === 1) t.splice(t.length - 1, 0, '<span aria-hidden="true"></span>');   // Amendments stays bottom-right
  return `<section style="padding-top:14px;">
      <div class="section-head"><span class="emoji">${icon('globe')}</span><h2>Study</h2></div>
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
  return `${kind === 'word-match' ? '<a class="back-link" href="#vocab-hub">← Back to Vocabulary</a>' : '<a class="back-link" href="#study">← Back to Study</a>'}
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
  let set = null, cur = '';
  if(/^(synonym|antonym|idiom)-match-game$/.test(parts[0] || '')){ set = SW.word; cur = '#' + parts[0]; }
  else if(parts[0] === 'irregular-verbs' && parts[1]){ set = SW.iv; cur = '#irregular-verbs/' + parts[1]; }
  if(!set) return;
  const bl = app.querySelector('.back-link'); if(!bl || app.querySelector('.bt-sw')) return;
  bl.insertAdjacentHTML('afterend', '<div class="hub-seg bt-sw" role="tablist">' + set.map(x => '<a href="' + x[1] + '" role="tab"' + (x[1] === cur ? ' class="on" aria-selected="true"' : '') + '>' + x[0] + '</a>').join('') + '</div>');
}
function renderRoute(){
  const app = document.getElementById('app');
  const parts = location.hash.replace(/^#/, '').split('/').filter(Boolean);
  if(typeof toolCleanup !== 'undefined' && toolCleanup){ toolCleanup(); toolCleanup = null; }
  // keep an in-progress game in storage while on it, drop it from memory when leaving (same as the main app)
  if(parts[0] === 'idiom-match-game' && idiomMatchState){ btSaveState(IDIOM_MATCH_STATE_KEY, idiomMatchState); }
  if(parts[0] !== 'idiom-match-game' && idiomMatchState){ idiomMatchState = null; }
  if(parts[0] === 'antonym-match-game' && antMatchState){ btSaveState(ANT_MATCH_STATE_KEY, antMatchState); }
  if(parts[0] !== 'antonym-match-game' && antMatchState){ antMatchState = null; }
  if(parts[0] === 'synonym-match-game' && synMatchState){ btSaveState(SYN_MATCH_STATE_KEY, synMatchState); }
  if(parts[0] !== 'synonym-match-game' && synMatchState){ synMatchState = null; }
  let html;
  if(parts[0] === 'idiom-match-game') html = viewIdiomMatchGame();
  else if(parts[0] === 'antonym-match-game') html = viewAntMatchGame();
  else if(parts[0] === 'synonym-match-game') html = viewSynMatchGame();
  else if(parts[0] === 'word-match' || parts[0] === 'vocab-hub' || parts[0] === 'grammar-hub') html = viewStudyHub(parts[0]);
  else if(parts[0] === 'irregular-verbs' && parts[1] === 'practice') html = viewIrregularVerbsPractice();
  else if(parts[0] === 'irregular-verbs' && parts[1]) html = viewIrregularVerbsTable(parts[1]);
  else if(parts[0] === 'irregular-verbs') html = viewIrregularVerbsHub();
  else if(parts[0] === 'mock-timer') html = '<div class="tool" id="toolRoot"><div class="empty-card">Loading...</div></div>';
  else html = viewStudy();
  app.innerHTML = html;
  window.scrollTo(0, 0);
  if(parts[0] === 'mock-timer'){ const tr = document.getElementById('toolRoot'); tr.innerHTML = ''; toolCleanup = TOOL_MOUNT['mock-timer'](tr); }
  if(parts[0] === 'irregular-verbs' && parts[1] === 'practice'){ wireIrregularVerbsPractice(app); }
  else if(parts[0] === 'irregular-verbs' && parts[1]){ wireIrregularVerbsSearch(app); }
  segExtras(app, parts);
}
/* the three Word Match games: same delegated actions the main app uses */
document.addEventListener('click', function(e){
  const t = e.target.closest && e.target.closest('[data-action]'); if(!t) return;
  const a = t.getAttribute('data-action');
  const M = {
    'syn-match-start': synMatchStart, 'syn-match-quit': synMatchQuit, 'syn-match-answer': () => synMatchAnswer(t.dataset.picked),
    'ant-match-start': antMatchStart, 'ant-match-quit': antMatchQuit, 'ant-match-answer': () => antMatchAnswer(t.dataset.picked),
    'idiom-match-start': idiomMatchStart, 'idiom-match-quit': idiomMatchQuit, 'idiom-match-answer': () => idiomMatchAnswer(t.dataset.picked)
  };
  if(M[a]){ e.preventDefault(); M[a](); }
});
window.addEventListener('hashchange', renderRoute);
renderRoute();
