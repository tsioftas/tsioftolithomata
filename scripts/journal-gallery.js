// Makes the images inside a journal entry open in lightGallery when clicked.
// All figures of an entry are collected into a single dynamic gallery, so the
// reader can swipe/zoom through them starting from whichever one they clicked.
//
// This runs both on the standalone localised pages (via DOMContentLoaded) and on
// the language-switching shell, where journal.js injects the content and then
// calls window.initJournalGallery() explicitly (injected <script> tags do not
// execute, so the shell must own the initialisation).

(function () {
    const FIG_VARS = ['ground', 'ink', 'muted', 'outline', 'track', 'body', 'vert', 'vert-a',
                      'mint', 'peach', 'grey', 'teal', 'rust', 'gold', 'plum'];

    // An inlined chart SVG as an image URL, with the current theme's --fig-* colours
    // baked in and the page ground behind it (the lightbox backdrop is black).
    function svgSrc(svg) {
        const root = getComputedStyle(document.documentElement);
        const vars = FIG_VARS.map(function (n) {
            const v = root.getPropertyValue('--fig-' + n).trim();
            return v ? '--fig-' + n + ':' + v + ';' : '';
        }).join('');
        const copy = svg.cloneNode(true);
        const vb = svg.viewBox.baseVal;
        copy.setAttribute('width', vb.width * 2);
        copy.setAttribute('height', vb.height * 2);
        copy.setAttribute('style', vars);
        const bg = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
        ['x', 'y', 'width', 'height'].forEach(function (k) { bg.setAttribute(k, vb[k]); });
        bg.setAttribute('style', 'fill:' + root.getPropertyValue('--ground').trim());
        copy.insertBefore(bg, copy.firstChild);
        return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(new XMLSerializer().serializeToString(copy));
    }

    function buildGallery() {
        const content = document.querySelector('.journal-entry-content');
        if (!content) {
            return;
        }

        const items = [];
        const svgs = [];  // [item, svg]: src rebuilt on open, so a theme switch shows
        // Figures, plus images in a table caption (e.g. the CY_7 table key).
        content.querySelectorAll('figure, table > caption').forEach(function (box) {
            const img = box.querySelector('img, svg.fig-svg');
            // An image wrapped in a link (e.g. an embedded figure from another site) opens its link, not the lightbox.
            if (!img || img.closest('a')) {
                return;
            }
            const caption = box.tagName === 'FIGURE' ? box.querySelector('figcaption') : box.cloneNode(true);
            if (caption && caption.tagName === 'CAPTION') {
                caption.querySelectorAll('img, svg').forEach(function (el) { el.remove(); });
            }
            const index = items.length;
            const src = img.tagName === 'IMG' ? img.getAttribute('src') : svgSrc(img);
            items.push({
                src: src,
                thumb: src,
                subHtml: caption ? caption.innerHTML : ''
            });
            if (img.tagName !== 'IMG') {
                svgs.push([items[index], img]);
            }
            img.style.cursor = 'zoom-in';
            img.addEventListener('click', function () {
                openAt(index);
            });
        });

        if (!items.length) {
            return;
        }

        let holder = document.getElementById('journal-lg-holder');
        if (!holder) {
            holder = document.createElement('div');
            holder.id = 'journal-lg-holder';
            holder.style.display = 'none';
            document.body.appendChild(holder);
        }

        function openAt(index) {
            svgs.forEach(function (pair) {
                pair[0].src = pair[0].thumb = svgSrc(pair[1]);
            });
            if (holder._lgInstance && svgs.length) {
                holder._lgInstance.refresh(items);
            }
            if (!holder._lgInstance) {
                holder._lgInstance = lightGallery(holder, {
                    dynamic: true,
                    plugins: [lgZoom],
                    thumbnail: true,
                    loop: true,
                    dynamicEl: items
                });
                closeLightGalleryOnBack(holder, holder._lgInstance);
            }
            holder._lgInstance.openGallery(index);
        }
    }

    function initJournalGallery() {
        // lightGallery may still be loading (especially right after a fetch on
        // the shell); wait for it before wiring things up.
        if (typeof lightGallery === 'undefined' || typeof lgZoom === 'undefined') {
            return setTimeout(initJournalGallery, 100);
        }
        // Drop any instance from a previous language so it doesn't pile up.
        const previous = document.getElementById('journal-lg-holder');
        if (previous) {
            if (previous._lgInstance) {
                try { previous._lgInstance.destroy(); } catch (e) { /* noop */ }
            }
            previous.remove();
        }
        buildGallery();
    }

    window.initJournalGallery = initJournalGallery;
    document.addEventListener('DOMContentLoaded', initJournalGallery);
})();
