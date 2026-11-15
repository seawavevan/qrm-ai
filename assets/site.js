(() => {
  'use strict';
  const iframe = document.getElementById('slides');
  if (!iframe) return;
  const viewer = document.getElementById('viewer');
  const select = document.getElementById('slide-select');
  const status = document.getElementById('viewer-status');
  const position = document.getElementById('slide-position');
  const previous = document.getElementById('previous');
  const next = document.getElementById('next');
  const expand = document.getElementById('expand');
  const separate = document.getElementById('separate');
  let deck;
  function exitTheater() {
    viewer.classList.remove('theater'); document.body.style.overflow = '';
    expand.textContent = '全屏查看';
  }
  function sync(event) {
    const state = event?.detail;
    const index = state ? state.index : deck.index();
    const id = state ? state.id : deck.ids()[index];
    position.textContent = `${index + 1} / ${deck.count()}`;
    select.value = id;
    previous.disabled = state ? state.previousDisabled : index === 0;
    next.disabled = state ? state.nextDisabled : false;
    separate.href = iframe.src.split('#')[0] + '#' + id.toLowerCase();
  }
  function ready() {
    try {
      deck = iframe.contentWindow.deck;
      if (!deck) { status.textContent = '课件未能完成加载，请刷新页面或单独打开。'; return; }
      iframe.contentDocument.addEventListener('deckchange', sync);
      sync(); status.hidden = true;
      [previous,next,select,...document.querySelectorAll('[data-slide]')].forEach(el => el.disabled = false);
      sync();
    } catch (_) { status.textContent = '请使用下方“单独打开课件”继续阅读。'; }
  }
  iframe.addEventListener('load', ready);
  if (iframe.contentDocument?.readyState === 'complete' && iframe.contentWindow.deck) ready();
  previous.addEventListener('click', () => deck?.prev());
  next.addEventListener('click', () => deck?.next());
  select.addEventListener('change', () => deck?.go(select.value));
  document.querySelectorAll('[data-slide]').forEach(button => button.addEventListener('click', () => deck?.go(button.dataset.slide)));
  expand.addEventListener('click', async () => {
    if (viewer.classList.contains('theater')) { exitTheater(); return; }
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await viewer.requestFullscreen();
    } catch (_) {
      viewer.classList.add('theater'); document.body.style.overflow = 'hidden';
      expand.textContent = '退出全屏';
    }
  });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') exitTheater(); });
  document.addEventListener('fullscreenchange', () => { expand.textContent = document.fullscreenElement ? '退出全屏' : '全屏查看'; });
})();
