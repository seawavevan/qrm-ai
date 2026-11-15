/* Student presentation driver. No instructor notes or presenter windows. */
(() => {
  'use strict';
  const slides = [...document.querySelectorAll('.slide')];
  const stage = document.getElementById('stage');
  let current = 0, overview = false;
  const initialHash = location.hash;
  const position = document.getElementById('hud-pos');
  const previous = document.getElementById('deck-prev');
  const following = document.getElementById('deck-next');
  document.body.classList.toggle('embedded', window.parent !== window);
  slides.forEach((slide, index) => {
    const wrap = document.createElement('div');
    wrap.className = 'slide-wrap';
    slide.before(wrap); wrap.append(slide);
    wrap.addEventListener('click', () => { if (overview) { setOverview(false); go(index); } });
  });
  const fragments = slide => [...slide.querySelectorAll('.frag')];
  const revealed = slide => fragments(slide).filter(f => f.classList.contains('on')).length;
  function reveal(slide, count) { fragments(slide).forEach((f, i) => f.classList.toggle('on', i < count)); }
  function notify() {
    position.textContent = `${current + 1} / ${slides.length}`;
    previous.disabled = current === 0 && revealed(slides[current]) === 0;
    following.disabled = current === slides.length - 1 && revealed(slides[current]) === fragments(slides[current]).length;
    document.getElementById('progress').style.width = `${(current + 1) / slides.length * 100}%`;
    document.dispatchEvent(new CustomEvent('deckchange', {detail: {index:current, total:slides.length, id:slides[current].dataset.id, previousDisabled:previous.disabled, nextDisabled:following.disabled}}));
  }
  function go(index, preserve = false) {
    current = Math.max(0, Math.min(slides.length - 1, index));
    slides.forEach((s, i) => s.classList.toggle('active', overview || i === current));
    if (!preserve) reveal(slides[current], 0);
    history.replaceState(null, '', '#' + slides[current].dataset.id.toLowerCase());
    notify();
  }
  function next() {
    if (overview) return;
    const slide = slides[current], n = revealed(slide);
    if (n < fragments(slide).length) { reveal(slide, n + 1); notify(); }
    else if (current < slides.length - 1) go(current + 1);
  }
  function prev() {
    if (overview) return;
    const slide = slides[current], n = revealed(slide);
    if (n > 0) { reveal(slide, n - 1); notify(); }
    else if (current > 0) { go(current - 1, true); reveal(slides[current], Infinity); notify(); }
  }
  function fit() { if (!overview) stage.style.transform = `scale(${Math.min(innerWidth / 1600, innerHeight / 900)})`; }
  function setOverview(value) {
    overview = value; document.body.classList.toggle('overview', value);
    slides.forEach((s,i) => s.classList.toggle('active', value || i === current));
    if (!value) { reveal(slides[current], 0); fit(); }
    document.getElementById('deck-overview').setAttribute('aria-pressed', String(value));
    notify();
  }
  async function fullscreen() {
    try { if (document.fullscreenElement) await document.exitFullscreen(); else await document.documentElement.requestFullscreen(); }
    catch (_) { /* The enclosing course page offers a separate-window alternative. */ }
  }
  previous.addEventListener('click', prev);
  following.addEventListener('click', next);
  document.getElementById('deck-overview').addEventListener('click', () => setOverview(!overview));
  document.getElementById('deck-fullscreen').addEventListener('click', fullscreen);
  document.addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA|SELECT|BUTTON)$/.test(e.target.tagName)) return;
    if (['ArrowRight','ArrowDown','PageDown',' '].includes(e.key)) { e.preventDefault(); next(); }
    else if (['ArrowLeft','ArrowUp','PageUp'].includes(e.key)) { e.preventDefault(); prev(); }
    else if (e.key === 'Home') { e.preventDefault(); go(0); }
    else if (e.key === 'End') { e.preventDefault(); go(slides.length - 1); }
    else if (e.key.toLowerCase() === 'o') setOverview(!overview);
    else if (e.key === 'Escape') setOverview(false);
    else if (e.key.toLowerCase() === 'f') fullscreen();
  });
  window.addEventListener('resize', fit);
  function fromHash() {
    const id = location.hash.slice(1).toLowerCase();
    const index = slides.findIndex(s => s.dataset.id.toLowerCase() === id);
    if (index >= 0) go(index);
  }
  window.addEventListener('hashchange', fromHash);
  window.deck = {
    next, prev, count: () => slides.length, index: () => current,
    ids: () => slides.map(s => s.dataset.id),
    go: id => { const i = typeof id === 'number' ? id - 1 : slides.findIndex(s => s.dataset.id.toLowerCase() === String(id).toLowerCase()); if (i >= 0) { setOverview(false); go(i); } },
    overview: () => setOverview(!overview)
  };
  if (window.renderMathInElement) window.renderMathInElement(document.body, {
    delimiters: [{left:'$$',right:'$$',display:true},{left:'\\[',right:'\\]',display:true},{left:'\\(',right:'\\)',display:false}],
    throwOnError:false, strict:false
  });
  fit();
  const initialIndex = slides.findIndex(s => s.dataset.id.toLowerCase() === initialHash.slice(1).toLowerCase());
  go(initialIndex >= 0 ? initialIndex : 0);
})();
