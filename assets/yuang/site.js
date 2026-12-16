(() => {
  'use strict';
  const $ = (selector, scope = document) => scope.querySelector(selector);
  const all = (selector, scope = document) => [...scope.querySelectorAll(selector)];

  const more = $('#more');
  if (more) {
    const text = $('#current-work');
    const narrow = window.matchMedia('(max-width: 34em)');
    let expanded = false;
    const update = () => {
      more.hidden = !narrow.matches;
      text.hidden = narrow.matches && !expanded;
      more.setAttribute('aria-expanded', String(!text.hidden));
      more.textContent = expanded ? 'Less' : 'More';
    };
    more.addEventListener('click', () => { expanded = !expanded; update(); });
    narrow.addEventListener?.('change', update);
    update();
  }

  const music = $('#music');
  const listen = $('#listen');
  if (music && listen && music.canPlayType('audio/mpeg')) {
    $('.sample').hidden = false;
    const label = $('span', listen);
    const playing = active => {
      label.textContent = active ? 'Pause' : (music.currentTime && !music.ended ? 'Resume' : 'Listen to');
      listen.setAttribute('aria-pressed', String(active));
    };
    const fallback = () => {
      const link = document.createElement('a');
      link.href = music.src;
      link.textContent = 'Trailhead (MP3)';
      listen.replaceWith(link);
    };
    listen.addEventListener('click', async () => {
      if (!music.paused) {
        music.pause();
        return;
      }
      try { await music.play(); }
      catch (e) { if (e.name !== 'AbortError') fallback(); }
    });
    music.addEventListener('play', () => playing(true));
    music.addEventListener('pause', () => playing(false));
    music.addEventListener('ended', () => playing(false));
    music.addEventListener('error', fallback, { once: true });
    window.addEventListener('pagehide', () => music.pause());
  }

  const copy = $('#copy');
  if (copy) {
    const original = copy.textContent;
    let timer;
    copy.addEventListener('click', async () => {
      const citation = $('pre');
      try {
        await navigator.clipboard.writeText(citation.textContent.trim());
        copy.textContent = 'Copied';
      } catch {
        const selection = window.getSelection();
        const range = document.createRange();
        range.selectNodeContents(citation);
        selection.removeAllRanges();
        selection.addRange(range);
        copy.textContent = 'Selected for copying';
      }
      clearTimeout(timer);
      timer = setTimeout(() => { copy.textContent = original; }, 2400);
    });
  }

  const benchmark = $('#benchmark');
  if (benchmark) {
    const buttons = all('[data-set]',benchmark);
    const rows = all('[data-values]',benchmark).map(el => ({el,values:JSON.parse(el.dataset.values)}));
    buttons.forEach(button => button.addEventListener('click', () => {
      buttons.forEach(b => b.setAttribute('aria-pressed',String(b === button)));
      for (const {el,values} of rows) {
        const [mean,sd] = values[Number(button.dataset.set)];
        $('.score', el).textContent = mean.toFixed(2)+' ± '+sd.toFixed(2);
        $('.bar i', el).style.width = mean+'%';
      }
    }));
  }

  const loop = $('#correction');
  if (loop) {
    const raw = $('.raw').points;
    const line = $('.corrected');
    const from = Array.from(raw, p => [p.x,p.y]);
    const to = Array.from(line.points, p => [p.x,p.y]);
    function correct() {
      const ratio = Number(loop.value) / 100;
      const coords = from.map((xy,i) => xy.map((v,j) => v+(to[i][j]-v)*ratio));
      line.setAttribute('points',coords.map(p=>p.join(',')).join(' '));
      const [x,y] = coords.at(-1);
      $('.end').setAttribute('cx',x);
      $('.end').setAttribute('cy',y);
      $('.loop-control output').textContent = loop.value+'%';
      loop.setAttribute('aria-valuetext',loop.value+'%');
    }
    loop.addEventListener('input',correct);
    correct();
  }

  const grid = $('.grid');
  if (grid) {
    const cells = all('.cell',grid);
    cells.forEach((cell,i) => {
      cell.disabled = false;
      cell.tabIndex = i === 0 ? 0 : -1;
      cell.addEventListener('click',() => {
        cells.forEach(other => {
          other.tabIndex = other === cell ? 0 : -1;
          other.setAttribute('aria-pressed', String(other === cell));
        });
        for (const key of ['sbp','dbp','mean']) $('#'+key).textContent = cell.dataset[key];
      });
      cell.addEventListener('keydown', e => {
        const step = {ArrowLeft:-1,ArrowRight:1,ArrowUp:-5,ArrowDown:5}[e.key];
        if (!step) return;
        e.preventDefault();
        const next = cells[i+step];
        if (!next || (step===-1 && i%5===0) || (step===1 && i%5===4)) return;
        next.focus(); next.click();
      });
    });
  }

  document.documentElement.classList.add('js');
})();
