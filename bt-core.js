/* Brain Train: words answered wrongly in any exercise, kept on this device only. Stored as [{k,w,d,s,t}], newest first. */
(function(){
  var KEY = 'amendments';
  function get(){ try{ var v = JSON.parse(localStorage.getItem(KEY) || '[]'); return Array.isArray(v) ? v : []; }catch(e){ return []; } }
  function put(a){ try{ localStorage.setItem(KEY, JSON.stringify(a)); }catch(e){} }
  window.DeskAmend = {
    get: get,
    add: function(w, d, src){
      w = String(w == null ? '' : w).trim(); d = String(d == null ? '' : d).trim(); if(!w || !d) return;
      var k = w.toLowerCase() + '|' + d.toLowerCase();
      var a = get().filter(function(x){ return x.k !== k; });
      a.unshift({ k: k, w: w, d: d, s: src || '', t: Date.now() });
      if(a.length > 600) a.length = 600;
      put(a);
    },
    remove: function(k){ put(get().filter(function(x){ return x.k !== k; })); },
    clear: function(){ put([]); }
  };
})();
