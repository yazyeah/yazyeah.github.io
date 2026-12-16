(() => {
  'use strict';
  const $ = (selector, scope = document) => scope.querySelector(selector);
  const all = (selector, scope = document) => [...scope.querySelectorAll(selector)];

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

  const viewer = $('#viewer');
  if (viewer && typeof viewer.showModal === 'function') {
    const pan = $('.pan', viewer);
    const more = $('[data-zoom=in]', viewer);
    const less = $('[data-zoom=out]', viewer);
    const fit = $('[data-zoom=fit]', viewer);
    let picture, ratio, steps, maxWidth, drag;

    function size(step, point) {
      if (!viewer.open || !picture) return;
      // Retain the point of interest when zooming. The browser provides
      // scrolling, touch panning, Escape handling and focus restoration.
      const x = point?.x ?? pan.clientWidth / 2;
      const y = point?.y ?? pan.clientHeight / 2;
      const bounds = picture.getBoundingClientRect();
      const area = pan.getBoundingClientRect();
      const fx = (x + area.left - bounds.left) / (bounds.width || 1);
      const fy = (y + area.top - bounds.top) / (bounds.height || 1);
      const base = Math.min(pan.offsetWidth, pan.offsetHeight * ratio, maxWidth);
      if (!base) return;
      const limit = Math.ceil(Math.log2(maxWidth / base));
      steps = Math.max(0, Math.min(step, limit));
      const width = Math.min(maxWidth, Math.floor(base * 2 ** steps));
      picture.style.width = width + 'px';
      pan.classList.toggle('zoomed', steps > 0);
      pan.scrollLeft = steps ? fx * width - (point ? x : pan.clientWidth / 2) : 0;
      pan.scrollTop = steps ? fy * width / ratio - (point ? y : pan.clientHeight / 2) : 0;
      less.disabled = fit.disabled = steps === 0;
      more.disabled = steps === limit;
    }

    for (const plate of all('.plate')) {
      plate.setAttribute('aria-haspopup', 'dialog');
      plate.addEventListener('click', e => {
        if (e.metaKey || e.ctrlKey || e.altKey || e.shiftKey || e.button !== 0) return;
        e.preventDefault();
        const source = $('.visual img', plate);
        ratio = Number(source.getAttribute('width')) / Number(source.getAttribute('height'));
        maxWidth = source.classList.contains('architecture') ? 8192 : (plate.href.endsWith('.png') ? 2048 : 4096);
        $('#viewer-title', viewer).textContent = plate.dataset.figure;
        picture = new Image();
        picture.alt = source.alt;
        picture.draggable = false;
        picture.src = plate.href;
        pan.replaceChildren(picture);
        viewer.showModal();
        size(0);
      });
    }
    more.addEventListener('click', () => size(steps + 1));
    less.addEventListener('click', () => size(steps - 1));
    fit.addEventListener('click', () => size(0));
    $('[data-close]', viewer).addEventListener('click', () => viewer.close());
    // Touch, trackpad and arrow keys use the native scroll container.
    pan.addEventListener('pointerdown', e => {
      drag = null;
      if (!steps || e.pointerType !== 'mouse' || e.button !== 0 || e.target !== picture) return;
      picture.setPointerCapture(e.pointerId);
      drag = {x:e.clientX, y:e.clientY, left:pan.scrollLeft, top:pan.scrollTop};
    });
    pan.addEventListener('pointermove', e => {
      if (!drag || !e.buttons || !picture?.hasPointerCapture(e.pointerId)) return;
      const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (!drag.moved && Math.hypot(dx, dy) < 4) return;
      drag.moved = true;
      pan.classList.add('dragging');
      pan.scrollLeft = drag.left - dx;
      pan.scrollTop = drag.top - dy;
    });
    pan.addEventListener('lostpointercapture', () => pan.classList.remove('dragging'));
    viewer.addEventListener('click', e => {
      if (e.target === viewer) viewer.close();
      if (e.target !== picture || drag?.moved) return;
      const box = pan.getBoundingClientRect();
      size(steps ? 0 : 1, {x:e.clientX - box.left, y:e.clientY - box.top});
    });
    viewer.addEventListener('keydown', e => {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.key === '+' || e.key === '=') size(steps + 1);
      if (e.key === '-') size(steps - 1);
      if (e.key === '0') size(0);
    });
    viewer.addEventListener('close', () => {
      pan.replaceChildren();
      picture = null;
      drag = null;
    });
    window.addEventListener('resize', () => { if (viewer.open) size(steps); });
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
