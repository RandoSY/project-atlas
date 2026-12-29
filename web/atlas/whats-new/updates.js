(() => {
  const key = 'project-atlas.whats-new.seen.v1';
  function seen() {
    try {
      const data = JSON.parse(localStorage.getItem(key) || '[]');
      return new Set(Array.isArray(data) ? data : []);
    } catch { return new Set(); }
  }
  const badge = document.getElementById('atlas-unread');
  if (badge) {
    let current = [];
    function render() {
      const read = seen();
      const n = current.filter(id => !read.has(id)).length;
      badge.hidden = !n;
      badge.textContent = n ? String(n) : '';
      badge.setAttribute('aria-label', n + ' unread updates');
    }
    async function refresh() {
      render();
      try {
        const response = await fetch('whats-new/whats-new.json', {cache:'no-store'});
        if (!response.ok) return;
        current = (await response.json()).map(r => r.id);
        render();
      } catch { /* Keep the ordinary archive link available offline. */ }
    }
    window.addEventListener('pageshow',refresh);
    window.addEventListener('storage',render);
    return;
  }
  const articles = [...document.querySelectorAll('article[data-news]')];
  const buttons = [...document.querySelectorAll('#range button')];
  const known = seen();
  let count = 0;
  for (const card of articles) {
    if (!known.has(card.dataset.news)) {
      card.querySelector('.meta').append(' · New');
      count++;
    }
    known.add(card.dataset.news);
  }
  try { localStorage.setItem(key, JSON.stringify([...known])); } catch {}
  function select(btn) {
    const days = Number(btn.dataset.days);
    const now = new Date();
    const today = Date.UTC(now.getFullYear(),now.getMonth(),now.getDate());
    let n = 0;
    for (const card of articles) {
      card.hidden = !!days && today - Date.parse(card.dataset.day) >= days * 86400000;
      if (!card.hidden) n++;
    }
    buttons.forEach(b => b.setAttribute('aria-pressed',String(btn === b)));
    document.getElementById('status').textContent = n ?
      n + (n === 1 ? ' update' : ' updates') + (!days && count ? ' · ' + count + ' new on this browser' : '') :
      'No updates in this period. Choose All updates to see earlier work.';
  }
  buttons.forEach(b => b.onclick = () => select(b));
  document.getElementById('range').hidden = false;
  select(buttons[0]);
})();
