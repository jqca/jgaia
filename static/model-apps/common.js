/* 模範アプリ 共通：評価のポイント欄の更新と、動画用の案内（ツアー）
 * 各アプリは window.demoTour = [{say:'字幕と読み上げの文', hl:'#注目させる要素のCSSセレクタ', run:()=>{画面の操作}}, ...] を定義する。
 * 録画の台本（record.py）が runTour(各段の長さms) を呼ぶ。手で見るときは ?tour=1 で自動再生。
 */
(function(){
  window.setEval = function(n, html){
    var el = document.querySelector('[data-eval="'+n+'"] .live');
    if(!el) return;
    if(el.innerHTML !== html){ el.innerHTML = html; var li = el.closest('li'); li.classList.remove('flash'); void li.offsetWidth; li.classList.add('flash'); }
  };
  function cap(){ var c=document.getElementById('tour-cap'); if(!c){c=document.createElement('div');c.id='tour-cap';document.body.appendChild(c);} return c; }
  function clearHl(){ document.querySelectorAll('.tour-hl').forEach(function(e){e.classList.remove('tour-hl');}); }
  window.runTour = async function(durations){
    var steps = window.demoTour || []; window.__stepStarts = [];
    var c = cap(); c.style.display='block';
    for (var i=0;i<steps.length;i++){
      var s = steps[i]; clearHl();
      c.textContent = s.say; window.__stepStarts.push(performance.now());
      try{ if(s.run) await s.run(); }catch(e){ console.error(e); }
      if(s.hl){ var el=document.querySelector(s.hl); if(el){ el.classList.add('tour-hl'); el.scrollIntoView({behavior:'smooth',block:'center'}); } }
      var ms = (durations && durations[i]) || Math.max(3500, s.say.length*180);
      window.__tourStep = i;
      await new Promise(function(r){setTimeout(r, ms);});
    }
    clearHl(); c.style.display='none'; window.__tourDone = true;
  };
  window.addEventListener('load', function(){
    if(/[?&]tour=1/.test(location.search)) setTimeout(function(){ window.runTour(); }, 800);
  });
})();
