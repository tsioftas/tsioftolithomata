// The theatron (θέατρον, "a place for seeing"): our picture viewer. Photos and inline
// SVGs, zoom (wheel, double-tap, pinch), swipe, captions.
// openTheatron(items, index, {share}): items are {src, thumb, subHtml} or {svg, subHtml}.
'use strict';
(function () {
  const MAX_ZOOM = 6;      // relative to the fitted size, never to the image's pixels
  const RASTER_FIT = 2.5;  // a small photo is not blown up past this on opening
  const PATHS = {
    close: '<path d="M6 6l12 12M18 6L6 18"/>',
    prev: '<path d="M15 5l-7 7 7 7"/>',
    next: '<path d="M9 5l7 7-7 7"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.6v.01"/>',
  };
  const icon = name => `<svg class="th-icon" viewBox="0 0 24 24" aria-hidden="true">${PATHS[name]}</svg>`;
  function label(key, fallback) {
    const lang = typeof getLanguage === 'function' ? getLanguage() : 'en';
    return (typeof globalDict === 'object' && globalDict[lang] && globalDict[lang][key]) || fallback;
  }

  let dialog, stage, frame, panel, caption, thumbs, counter, zoomPill, shareBtn, infoBtn, prevBtn, nextBtn;
  let items = [], at = 0, opts = {}, generation = 0, returnFocus = null;
  let natW = 1, natH = 1, raster = true;
  let box = { cx: 0, cy: 0, w: 0, h: 0 }, fitW = 0, fitH = 0;
  let scale = 1, tx = 0, ty = 0;

  function build() {
    dialog = document.createElement('dialog');
    dialog.className = 'theatron';
    dialog.tabIndex = -1;  // takes the focus on opening, so no button wears a ring
    dialog.innerHTML = `
      <div class="th-stage">
        <div class="th-frame"></div>
        <button type="button" class="th-nav th-prev">${icon('prev')}</button>
        <button type="button" class="th-nav th-next">${icon('next')}</button>
        <span class="th-zoom" aria-hidden="true"></span>
        <div class="th-top">
          <span class="th-counter"></span>
          <button type="button" class="th-btn th-share" hidden></button>
          <button type="button" class="th-btn th-info" aria-pressed="true">${icon('info')}</button>
          <button type="button" class="th-btn th-close">${icon('close')}</button>
        </div>
      </div>
      <aside class="th-panel">
        <div class="th-caption"></div>
        <div class="th-thumbs" role="group"></div>
      </aside>`;
    document.body.appendChild(dialog);
    const $ = s => dialog.querySelector(s);
    stage = $('.th-stage'); frame = $('.th-frame'); panel = $('.th-panel');
    caption = $('.th-caption'); thumbs = $('.th-thumbs'); counter = $('.th-counter');
    zoomPill = $('.th-zoom'); shareBtn = $('.th-share'); infoBtn = $('.th-info');
    prevBtn = $('.th-prev'); nextBtn = $('.th-next');

    $('.th-close').addEventListener('click', () => dialog.close());
    prevBtn.addEventListener('click', () => go(-1));
    nextBtn.addEventListener('click', () => go(1));
    infoBtn.addEventListener('click', () => setBare(!dialog.classList.contains('is-bare')));
    shareBtn.addEventListener('click', () => opts.share && opts.share(at));
    dialog.addEventListener('close', onClose);
    dialog.addEventListener('keydown', onKey);
    stage.addEventListener('wheel', onWheel, { passive: false });
    stage.addEventListener('pointerdown', onDown);
    stage.addEventListener('pointermove', onMove);
    stage.addEventListener('pointerup', onUp);
    stage.addEventListener('pointercancel', onUp);
    new ResizeObserver(() => { if (dialog.open) refit(); }).observe(stage);
  }

  function labelControls() {
    dialog.querySelector('.th-close').setAttribute('aria-label', label('close', 'Close'));
    prevBtn.setAttribute('aria-label', label('tts-back', 'Previous'));
    nextBtn.setAttribute('aria-label', label('tts-forward', 'Next'));
    if (typeof shareLabel === 'function') shareBtn.setAttribute('aria-label', shareLabel('share-sample'));
    setBare(false);
  }

  // The caption, thumbnails and buttons fold away, leaving the picture alone.
  function setBare(bare) {
    dialog.classList.toggle('is-bare', bare);
    infoBtn.setAttribute('aria-pressed', String(!bare));
    infoBtn.setAttribute('aria-label', label(bare ? 'show-controls' : 'hide-controls', bare ? 'Show controls' : 'Hide controls'));
    panel.inert = bare;
  }

  window.openTheatron =function (list, index, options) {
    if (!dialog) build();
    items = list; opts = options || {}; at = Math.max(0, Math.min(index || 0, items.length - 1));
    returnFocus = document.activeElement;
    shareBtn.hidden = !opts.share;
    if (opts.share && typeof SHARE_ICON_SVG === 'string') shareBtn.innerHTML = SHARE_ICON_SVG;
    dialog.classList.toggle('is-single', items.length < 2);
    buildThumbs();
    labelControls();
    document.documentElement.classList.add('th-open');
    dialog.showModal();
    dialog.focus();
    if (window.overlayOpened) window.overlayOpened(() => dialog.close());
    show(at, 0);
  };

  function onClose() {
    generation++;
    frame.replaceChildren();
    document.documentElement.classList.remove('th-open');
    if (window.overlayClosed) window.overlayClosed();
    if (returnFocus && returnFocus.focus) returnFocus.focus({ preventScroll: true });
  }

  function buildThumbs() {
    thumbs.replaceChildren();
    if (items.length < 2) return;
    items.forEach((item, i) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'th-thumb';
      b.setAttribute('aria-label', `${i + 1} / ${items.length}`);
      if (item.svg) {
        b.appendChild(item.svg.cloneNode(true));
      } else {
        const img = document.createElement('img');
        img.src = item.thumb || item.src;
        img.alt = '';
        img.decoding = 'async';
        b.appendChild(img);
      }
      b.addEventListener('click', () => show(i, i > at ? 1 : -1));
      thumbs.appendChild(b);
    });
  }

  function go(step) {
    if (items.length < 2) return;
    show((at + step + items.length) % items.length, step);
  }

  // dir: 0 opens in place, ±1 slides in from that side.
  function show(index, dir) {
    at = index;
    const gen = ++generation;
    const item = items[at];
    counter.textContent = items.length > 1 ? `${at + 1} / ${items.length}` : '';
    caption.innerHTML = item.subHtml || '';
    caption.scrollTop = 0;
    panel.hidden = !item.subHtml && items.length < 2;
    thumbs.querySelectorAll('.th-thumb').forEach((b, i) => b.setAttribute('aria-current', String(i === at)));
    const current = thumbs.children[at];
    if (current) thumbs.scrollTo({ left: current.offsetLeft - (thumbs.clientWidth - current.offsetWidth) / 2, top: current.offsetTop - (thumbs.clientHeight - current.offsetHeight) / 2, behavior: 'smooth' });

    let media;
    if (item.svg) {
      media = document.createElement('div');
      media.className = 'th-plate';
      // The clone keeps its id: the chart's own <style> is scoped by it.
      const svg = item.svg.cloneNode(true);
      svg.removeAttribute('width');
      svg.removeAttribute('height');
      media.appendChild(svg);
      const vb = item.svg.viewBox.baseVal;
      natW = vb.width; natH = vb.height; raster = false;
    } else {
      media = document.createElement('img');
      media.className = 'th-img';
      media.alt = '';
      media.draggable = false;
      raster = true;
      const full = new Image();
      full.src = item.src;
      if (item.thumb && item.thumb !== item.src) {
        media.src = item.thumb;
        media.classList.add('is-preview');
      }
      const ready = () => {
        if (gen !== generation) return;
        media.src = item.src;
        media.classList.remove('is-preview');
        natW = full.naturalWidth || natW; natH = full.naturalHeight || natH;
        refit();
      };
      full.decode().then(ready, ready);
      if (media.src) {
        media.addEventListener('load', () => {
          if (gen !== generation || !media.classList.contains('is-preview')) return;
          natW = media.naturalWidth; natH = media.naturalHeight;
          refit();
        }, { once: true });
      }
      preload(at + 1); preload(at - 1);
    }
    frame.replaceChildren(media);
    frame.style.opacity = '';
    dialog.style.removeProperty('--th-fade');
    scale = 1; tx = 0; ty = 0;
    if (raster && !media.src) { natW = 4; natH = 3; }
    refit();
    frame.classList.remove('th-enter-l', 'th-enter-r', 'th-enter');
    void frame.offsetWidth;
    frame.classList.add(dir > 0 ? 'th-enter-r' : dir < 0 ? 'th-enter-l' : 'th-enter');
  }

  function preload(i) {
    const item = items[(i + items.length) % items.length];
    if (item && item.src && !item.svg) new Image().src = item.src;
  }

  // The frame holds the picture at its fitted size; zoom and pan are a transform on top.
  function refit() {
    const cs = getComputedStyle(stage);
    const pl = parseFloat(cs.getPropertyValue('--pad-x')) || 0;
    const pr = parseFloat(cs.getPropertyValue('--pad-right')) || pl;
    const pt = parseFloat(cs.getPropertyValue('--pad-top')) || 0;
    const pb = parseFloat(cs.getPropertyValue('--pad-bottom')) || 0;
    const W = stage.clientWidth, H = stage.clientHeight;
    box = { w: Math.max(40, W - pl - pr), h: Math.max(40, H - pt - pb) };
    box.cx = pl + box.w / 2; box.cy = pt + box.h / 2;
    let k = Math.min(box.w / natW, box.h / natH);
    if (raster) k = Math.min(k, RASTER_FIT);
    fitW = natW * k; fitH = natH * k;
    Object.assign(frame.style, {
      width: fitW + 'px', height: fitH + 'px',
      left: (box.cx - fitW / 2) + 'px', top: (box.cy - fitH / 2) + 'px',
    });
    clampPan();
    apply(false);
  }

  function clampPan() {
    const limX = Math.max(0, (fitW * scale - stage.clientWidth) / 2 + 24);
    const limY = Math.max(0, (fitH * scale - stage.clientHeight) / 2 + 24);
    tx = scale <= 1 ? 0 : Math.max(-limX, Math.min(limX, tx));
    ty = scale <= 1 ? 0 : Math.max(-limY, Math.min(limY, ty));
  }

  function apply(animate, extra) {
    frame.style.transition = animate ? 'transform 0.32s var(--ease, ease), opacity 0.32s' : 'none';
    frame.style.transform = `translate(${tx}px, ${ty}px) scale(${scale})` + (extra || '');
    const zoomed = scale > 1.02;
    dialog.classList.toggle('is-zoomed', zoomed);
    zoomPill.textContent = zoomed ? scale.toFixed(1).replace(/\.0$/, '') + '×' : '';
  }

  // A point on screen, relative to the frame's resting centre.
  function local(x, y) {
    const r = stage.getBoundingClientRect();
    return { x: x - r.left - box.cx, y: y - r.top - box.cy };
  }

  function zoomTo(s, x, y, animate) {
    s = Math.max(1, Math.min(MAX_ZOOM, s));
    const c = x === undefined ? { x: 0, y: 0 } : local(x, y);
    tx = c.x - (c.x - tx) * s / scale;
    ty = c.y - (c.y - ty) * s / scale;
    scale = s;
    clampPan();
    apply(animate);
  }

  function onWheel(e) {
    e.preventDefault();
    const rate = e.ctrlKey ? 0.01 : 0.0018;  // ctrl + wheel is a trackpad pinch
    zoomTo(scale * Math.exp(-e.deltaY * rate), e.clientX, e.clientY, false);
  }

  function onKey(e) {
    if (e.key === 'ArrowRight') go(1);
    else if (e.key === 'ArrowLeft') go(-1);
    else if (e.key === '+' || e.key === '=') zoomTo(scale * 1.5, undefined, undefined, true);
    else if (e.key === '-') zoomTo(scale / 1.5, undefined, undefined, true);
    else if (e.key === '0') zoomTo(1, undefined, undefined, true);
    else return;
    e.preventDefault();
  }

  // Gestures. One pointer pans when zoomed, otherwise swipes (sideways) or
  // dismisses (down). Two pointers pinch. A still tap toggles the chrome or zooms.
  const pts = new Map();
  let g = null, lastTap = null, tapTimer = null;

  function onDown(e) {
    if (e.target.closest('button') || (e.pointerType === 'mouse' && e.button !== 0)) return;
    stage.setPointerCapture(e.pointerId);
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    frame.style.willChange = 'transform';
    if (pts.size === 1) {
      g = { mode: null, x0: e.clientX, y0: e.clientY, tx0: tx, ty0: ty, t0: performance.now(), type: e.pointerType, target: e.target };
    } else if (pts.size === 2) {
      const [a, b] = [...pts.values()];
      const mid = local((a.x + b.x) / 2, (a.y + b.y) / 2);
      g = { mode: 'pinch', d0: Math.hypot(a.x - b.x, a.y - b.y), s0: scale,
            qx: (mid.x - tx) / scale, qy: (mid.y - ty) / scale };
    }
  }

  function onMove(e) {
    if (!pts.has(e.pointerId) || !g) return;
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (g.mode === 'pinch') {
      if (pts.size < 2) return;
      const [a, b] = [...pts.values()];
      const mid = local((a.x + b.x) / 2, (a.y + b.y) / 2);
      scale = Math.max(0.6, Math.min(MAX_ZOOM * 1.25, g.s0 * Math.hypot(a.x - b.x, a.y - b.y) / g.d0));
      tx = mid.x - g.qx * scale;
      ty = mid.y - g.qy * scale;
      apply(false);
      return;
    }
    const dx = e.clientX - g.x0, dy = e.clientY - g.y0;
    if (!g.mode) {
      if (Math.hypot(dx, dy) < 8) return;
      g.mode = scale > 1.02 ? 'pan' : Math.abs(dx) > Math.abs(dy) ? (items.length > 1 ? 'swipe' : 'none')
             : (g.type === 'mouse' ? 'none' : 'dismiss');
    }
    if (g.mode === 'pan') {
      tx = g.tx0 + dx; ty = g.ty0 + dy;
      clampPan();
      apply(false);
    } else if (g.mode === 'swipe') {
      frame.style.transition = 'none';
      frame.style.transform = `translateX(${dx}px)`;
      frame.style.opacity = String(1 - Math.min(0.5, Math.abs(dx) / stage.clientWidth));
    } else if (g.mode === 'dismiss') {
      const pull = Math.max(0, dy);
      frame.style.transition = 'none';
      frame.style.transform = `translateY(${pull}px) scale(${1 - Math.min(0.15, pull / 1500)})`;
      dialog.style.setProperty('--th-fade', String(Math.max(0.35, 1 - pull / 400)));
    }
  }

  function onUp(e) {
    if (!pts.has(e.pointerId)) return;
    const p = pts.get(e.pointerId);
    pts.delete(e.pointerId);
    if (!g) return;
    if (g.mode === 'pinch') {
      if (pts.size === 1) {  // carry on as a pan with the finger left down
        const [rest] = [...pts.values()];
        g = { mode: 'pan', x0: rest.x, y0: rest.y, tx0: tx, ty0: ty };
        return;
      }
      settle();
      return;
    }
    if (pts.size) return;
    frame.style.willChange = '';
    const dx = p.x - g.x0, dy = p.y - g.y0, dt = performance.now() - g.t0;
    if (!g.mode) {
      tap(p.x, p.y, g.type, g.target);
    } else if (g.mode === 'swipe') {
      const fast = Math.abs(dx) / dt > 0.45;
      if (Math.abs(dx) > Math.min(90, stage.clientWidth * 0.18) || (fast && Math.abs(dx) > 30)) {
        frame.style.transition = 'transform 0.2s ease-in, opacity 0.2s';
        frame.style.transform = `translateX(${Math.sign(dx) * stage.clientWidth * 0.6}px)`;
        frame.style.opacity = '0';
        const step = dx < 0 ? 1 : -1;
        setTimeout(() => go(step), 160);
      } else {
        frame.style.opacity = '';
        apply(true);
      }
    } else if (g.mode === 'dismiss') {
      if (dy > 110 || (dy > 40 && dy / dt > 0.5)) {
        dialog.close();
      } else {
        dialog.style.removeProperty('--th-fade');
        apply(true);
      }
    } else if (g.mode === 'pan') {
      settle();
    }
    g = null;
  }

  function settle() {
    frame.style.willChange = '';
    scale = Math.max(1, Math.min(MAX_ZOOM, scale));
    clampPan();
    apply(true);
  }

  // Taps wait a moment to see whether a second one makes it a double tap.
  function tap(x, y, type, target) {
    const now = performance.now();
    if (lastTap && now - lastTap.t < 300 && Math.hypot(x - lastTap.x, y - lastTap.y) < 40) {
      clearTimeout(tapTimer);
      lastTap = null;
      zoomTo(scale > 1.02 ? 1 : 2.5, x, y, true);
      return;
    }
    lastTap = { t: now, x, y };
    clearTimeout(tapTimer);
    tapTimer = setTimeout(() => {
      lastTap = null;
      if (type !== 'mouse') setBare(!dialog.classList.contains('is-bare'));
      else if (!frame.contains(target) && scale <= 1.02) dialog.close();
    }, 300);
  }
})();
