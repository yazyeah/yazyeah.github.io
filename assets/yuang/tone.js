// Apply the saved page brightness before the stylesheet or the body paints.
(() => {
  const key = 'yuang.brightness.v1';
  const root = document.documentElement;
  const theme = document.querySelector('meta[name=theme-color]');
  const luminance = c => {
    const v = c / 255;
    return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
  };
  const grey = c => 'rgb(' + c + ',' + c + ',' + c + ')';
  function apply(value) {
    const level = Math.round(Math.min(100, Math.max(0, Number(value) || 0)));
    const mix = (1 - Math.cos(level * Math.PI / 100)) / 2;
    const paper = Math.round(mix * 255);
    const lum = luminance(paper) + .05;
    const dark = 1.05 / lum > lum / .05;
    const ink = dark ? 255 : 0;
    // Converge secondary text on solid ink at the crossover in the middle.
    const contrast = c => dark ? (luminance(c) + .05) / lum : lum / (luminance(c) + .05);
    let muted = dark ? 177 : 85;
    while (muted !== ink && contrast(muted) < 5.6) muted += dark ? 1 : -1;
    const tint = amount => Math.round(paper + (ink - paper) * amount);
    // At middle brightness, reduce shading behind text and strengthen controls.
    const inkOn = bg => dark ? 1.05 / (luminance(bg) + .05) : (luminance(bg) + .05) / .05;
    let wash = 1, line = .55;
    while (wash > 0 && inkOn(tint(.26 * wash)) < 4.55) wash = Math.max(0, wash - .025);
    while (line < 1 && contrast(tint(line)) < 3.05) line = Math.min(1, line + .025);
    const vars = {
      '--paper':grey(paper), '--ink':grey(ink), '--muted':grey(muted),
      '--rule':grey(tint(.235)), '--faint':grey(tint(.075 * wash)),
      '--strong-rule':grey(tint(line)), '--wash':wash, '--brightness':level + '%'
    };
    for (const [name,v] of Object.entries(vars)) root.style.setProperty(name, v);
    root.dataset.mode = dark ? 'dark' : 'light';
    root.dataset.level = level;
    root.style.colorScheme = root.dataset.mode;
    theme.content = '#' + paper.toString(16).padStart(2, '0').repeat(3);
    const range = document.getElementById('brightness');
    if (range) {
      range.value = level;
      range.setAttribute('aria-valuetext', level + '%');
      range.title = level + '%';
      range.parentNode.querySelectorAll('[data-level]').forEach(el =>
        el.setAttribute('aria-pressed', el.dataset.level === String(level)));
    }
  }
  const preference = window.matchMedia('(prefers-color-scheme: dark)');
  function restore() {
    let value = null;
    try { value = localStorage.getItem(key); } catch {}
    apply(value ?? (preference.matches ? 18 : 100));
  }
  function save() {
    try { localStorage.setItem(key, root.dataset.level); } catch {}
  }
  restore();
  preference.addEventListener?.('change', restore);
  window.addEventListener('storage', e => { if (e.key === key || e.key === null) restore(); });
  window.addEventListener('pageshow', e => { if (e.persisted) restore(); });
  document.addEventListener('DOMContentLoaded', () => {
    const range = document.getElementById('brightness');
    apply(root.dataset.level);
    range.addEventListener('input', () => apply(range.value));
    range.addEventListener('change', save);
    document.querySelectorAll('[data-level]').forEach(button => {
      button.addEventListener('click', () => { apply(button.dataset.level); save(); });
    });
    root.classList.add('tone-ready');
  });
})();
