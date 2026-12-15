#!/usr/bin/env node
// Builds the SERVED grammar data (data/grammar/) from the plaintext sources (_src/grammar/, never deployed):
// every accepted answer is replaced by a one-way hash made with the page's own matcher (grammar.html), so the
// answers cannot be read from the downloaded JSON. Run after any change to _src/grammar or to the matcher.
const fs = require('fs'), path = require('path'), vm = require('vm'), crypto = require('crypto');
const root = path.resolve(__dirname, '..', '..');
const SRC = path.join(root, '_src', 'grammar'), OUT = path.join(root, 'data', 'grammar');
const html = fs.readFileSync(path.join(root, 'grammar.html'), 'utf8');
const region = html.slice(html.indexOf('// - answer normalisation -'), html.indexOf('// - drawing a set -'));
const fb = /var FALLBACK = \{[^\n]*\};/.exec(html)[0];
const pools = JSON.parse(fs.readFileSync(path.join(SRC, 'pools.json'), 'utf8'));
const ctx = vm.createContext({ unescape, encodeURIComponent, POOLS: pools });
vm.runInContext(fb + '\n' + region + '\nthis.api = { ggSha, ggKeyHash, setTopic(id){ GG_TOPIC = id; GG_DRS = /^drs-/.test(id); GG_NAMES = null; } };', ctx);
const api = ctx.api;
for (const s of ['', 'abc', 'gg1|x|was playing', 'café ünï 日本']) if (api.ggSha(s) !== crypto.createHash('sha256').update(s).digest('hex')) throw new Error('sha mismatch: ' + s);
const TAIL = new Set('on in at even if because when while although though every for with after before during until since from by'.split(' '));
function shortVariants(v) {
  const w = v.trim().split(/\s+/), out = [];
  for (let i = 4; i < w.length; i++) if (TAIL.has(w[i].toLowerCase().replace(/[^a-z]/g, ''))) out.push(w.slice(0, i).join(' ').replace(/[,;:]+$/, ''));
  return out;
}
const VERBS = new Set(JSON.parse(fs.readFileSync(path.join(__dirname, 'verb_forms.json'), 'utf8')));
const AUX = new Set('am is are was were be been being have has had do does did will would can could shall should may might must ought to not never always just also still'.split(' '));
const DET = new Set('a an the my your his her our their its this that these those some any every each no another'.split(' '));
// "cut off at the verb": subject + verb phrase up to and including the first content verb (needs at least two words)
function verbCut(v) {
  const w = v.trim().split(/\s+/);
  for (let i = 1; i < w.length; i++) {
    const x = w[i].toLowerCase().replace(/[^a-z']/g, '');
    if (AUX.has(x) || !VERBS.has(x)) continue;
    if (DET.has((w[i - 1] || '').toLowerCase())) continue;
    return i + 1 < w.length ? w.slice(0, i + 1).join(' ').replace(/[,;:?.!]+$/, '') : null;
  }
  return null;
}
fs.mkdirSync(OUT, { recursive: true });
for (const f of fs.readdirSync(OUT)) fs.unlinkSync(path.join(OUT, f));
let n = 0, fixed = 0;
for (const f of fs.readdirSync(SRC).sort()) {
  const src = path.join(SRC, f);
  if (f === 'index.json' || f === 'pools.json' || !f.endsWith('.json')) { if (f.endsWith('.json')) fs.copyFileSync(src, path.join(OUT, f)); continue; }
  const d = JSON.parse(fs.readFileSync(src, 'utf8'));
  api.setTopic(d.id);
  for (const lv of Object.keys(d.levels)) d.levels[lv] = d.levels[lv].map(it => {
    const inQ = new Set((it.q.match(/\{[mfscklpj]\d\}/g) || []));
    const a = it.a.map(group => {
      let vars = group;
      // a slot that only the key mentions (not the question) has no value the student can see: accept the pronoun / the noun shown in the question
      vars = [].concat(...vars.map(v => {
        const miss = [...new Set(v.match(/\{[mfscklpj]\d\}/g) || [])].filter(t => !inQ.has(t));
        if (!miss.length) return [v];
        fixed++;
        let out = v;
        miss.forEach(t => {
          const c = t.charAt(1);
          if (c === 'm') out = out.split(t).join('he'); else if (c === 'f') out = out.split(t).join('she');
          else { const m = /\bthe (\w+)[^\w]*$/.exec(it.q.replace(/\{[^}]*\}/g, '')); out = out.split(t).join(m ? m[1] : 'x'); }
        });
        return [out];
      }));
      if (/^drs-/.test(d.id)) vars = vars.concat(...vars.map(shortVariants), vars.map(verbCut).filter(Boolean)); // "keep it short": cut before a trailing detail
      const h = [...new Set(vars.map(v => api.ggKeyHash(v)))].sort();
      return h;
    });
    n++;
    return { q: it.q, a };
  });
  fs.writeFileSync(path.join(OUT, f), JSON.stringify(d) + '\n');
}
// DATA_V (cache-buster)
const h = crypto.createHash('sha1');
for (const f of fs.readdirSync(OUT).sort()) h.update(fs.readFileSync(path.join(OUT, f)));
const ver = h.digest('hex').slice(0, 10);
const g2 = html.replace(/var DATA_V = '[^']*';/, "var DATA_V = '" + ver + "';");
if (g2 !== html) fs.writeFileSync(path.join(root, 'grammar.html'), g2);
console.log(n + ' items hashed, ' + fixed + ' keys with unseen slots repaired, DATA_V ' + ver);
